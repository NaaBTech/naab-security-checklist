# Container Network Security Checklist

**Checklist ID:** CTR-NETWORK
**Domain:** 08 · Container & Orchestration Security
**Review State:** Draft / Authoring Complete
**Generated:** 2026-11-22
**Status:** Active

## Overview

Container network security encompasses the isolation, routing, filtering, and encryption of traffic
flowing between containerised workloads, between containers and host services, and across physical
host boundaries. Unlike traditional physical or virtual environments, container networks are
dynamically provisioned abstractions overlaying host packet filtering frameworks.

By default, standard container runtimes attach containers to shared bridge networks where all
containers can communicate freely without traffic inspection or authorization boundaries.
Furthermore, unconstrained port publishing frequently exposes private container listening ports
to public interfaces by binding indiscriminately to the wildcard IP address (0.0.0.0).

This checklist establishes mandatory controls for container network architectures across standalone
runtimes and container orchestration platforms. Assessment procedures verify that inter-container
communication on default bridges is disabled, port bindings strictly designate explicit interface
IPs, host networking namespace sharing is eliminated, multi-tier applications are segmented into
isolated user-defined networks, overlay communications are cryptographically encrypted in transit,
egress filtering enforces least privilege, and container interfaces resist spoofing and ARP poisoning.

## Controls

### CTR-NETWORK-001 Inter-Container Communication Disabling on Default Bridge

- **Requirement:** Container runtime configurations MUST disable unrestricted inter-container communication on the default bridge
  network (docker0) by explicitly configuring the inter-container communication parameter to false ('icc': false) in daemon.json
  or passing the '--icc=false' daemon flag. Container workloads requiring inter-service communication MUST be attached to isolated
  user-defined networks.
- **Security Objective:** Prevent unauthorized lateral movement and direct network access between unrelated containers sharing the
  default host bridge.
- **Risk:** If inter-container communication remains enabled on the default bridge, any compromised container can probe, sniff,
  and exploit every other container residing on the same host without routing restrictions.
- **Applicability:** All Docker engines and standalone container runtimes operating bridge networking.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the Docker daemon configuration file (/etc/docker/daemon.json) to verify the 'icc' setting:
     `grep '"icc"' /etc/docker/daemon.json`
  2. Query the active Docker bridge network configuration:
     `docker network inspect bridge --format '{{index .Options "com.docker.network.bridge.enable_icc"}}'`
  3. Verify that the runtime configuration explicitly reports false for default bridge ICC.
- **Expected Result:** The daemon configuration and active bridge network explicitly report 'com.docker.network.bridge.enable_icc'
  as false.
- **Evidence:** JSON configuration file extract from /etc/docker/daemon.json and output of docker network inspect bridge.
- **Remediation:** Set '"icc": false' in /etc/docker/daemon.json and restart the Docker service ('systemctl restart docker').
  Migrate multi-container application workloads to dedicated user-defined bridge networks.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.2.1 — <https://asvs.owasp.org/>

### CTR-NETWORK-002 Explicit Host Interface Binding for Published Container Ports

- **Requirement:** Container port mappings published to the host system MUST explicitly bind to a designated internal IP address
  or the local loopback interface (127.0.0.1) rather than defaulting to the wildcard address (0.0.0.0). Container runtimes and
  compose definitions MUST NOT expose management, debugging, or internal backend ports directly to all external host network
  interfaces.
- **Security Objective:** Prevent inadvertent external exposure of sensitive container services through default wildcard interface
  publishing.
- **Risk:** Publishing container ports with '-p 8080:80' binds the port to 0.0.0.0 by default, bypassing local host firewalls
  (such as UFW) via Docker-inserted iptables PREROUTING rules and exposing services to the public internet.
- **Applicability:** All container deployments publishing listening ports to host network interfaces.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect all active container port bindings across the host:
     `docker ps --format 'table {{.Names}}\t{{.Ports}}'`
  2. Identify any port mappings that listen on 0.0.0.0 or omit an explicit binding IP address:
     `docker inspect --format '{{.Name}} -> {{json .NetworkSettings.Ports}}' $(docker ps -q) | grep '0.0.0.0'`
  3. Review Compose definitions and run scripts to verify all port publish specifications include an explicit host IP prefix (such
     as '127.0.0.1:8080:80').
- **Expected Result:** Zero container ports are mapped to 0.0.0.0 without documented public architectural authorization; all
  internal ports bind strictly to 127.0.0.1 or designated private interfaces.
- **Evidence:** Command output transcript of docker ps and docker inspect port binding evaluations.
- **Remediation:** Modify container run arguments and Compose files to prepend the explicit internal binding IP address (for
  example, '127.0.0.1:8080:80' or '10.0.1.5:8080:80'). Recreate affected containers.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-4, CM-7, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.2 — <https://asvs.owasp.org/>

### CTR-NETWORK-003 Elimination of Host Network Namespace Sharing

- **Requirement:** Application container workloads MUST NOT share the host network namespace ('--net=host' or 'hostNetwork:
  true'). Workloads MUST execute within dedicated network namespaces. Host network mode MUST be strictly restricted to core
  infrastructure agents (such as CNI network plugins, node metric collectors, or ingress load balancers) with documented
  architecture exceptions.
- **Security Objective:** Enforce network namespace boundary isolation between container processes and host network interfaces.
- **Risk:** Containers executing with host networking share the host network stack, allowing container processes to listen on
  privileged host ports, capture localhost traffic from other services, bypass network policies, and evade container-level network
  controls.
- **Applicability:** All application container workloads across Docker, Podman, and Kubernetes clusters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect active container network modes across the runtime host:
     `docker inspect --format '{{.Name}}: {{.HostConfig.NetworkMode}}' $(docker ps -q) | grep -i ': host'`
  2. In Kubernetes environments, inspect pod specifications for hostNetwork enablement:
     `kubectl get pods -A -o custom-columns=NAMESPACE:.metadata.namespace,NAME:.metadata.name,HOSTNET:.spec.hostNetwork | grep
     'true'`
  3. Verify that zero application workloads are configured with host network namespace sharing.
- **Expected Result:** Zero application containers or pods share the host network namespace; only authorized cluster system
  daemons utilize host network mode.
- **Evidence:** Inspection output from docker inspect and kubectl pod evaluations demonstrating absent hostNetwork configurations.
- **Remediation:** Remove '--net=host' from Docker execution flags and set 'hostNetwork: false' in pod specifications. Expose
  required container ports through standard bridge, overlay, or Kubernetes Service abstractions.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, SC-7, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V15.2.5 — <https://asvs.owasp.org/>

### CTR-NETWORK-004 Container Workload Segmentation via User-Defined Networks

- **Requirement:** Container workloads belonging to distinct security zones or application tiers (such as public web tiers,
  application logic tiers, and persistent database tiers) MUST be segmented into separate user-defined bridge or overlay networks.
  Multi-tier containers MUST NOT share a flat, unsegmented network segment without an intermediate routing gateway or proxy.
- **Security Objective:** Confine container network connectivity to authorized intra-tier and inter-tier communication paths.
- **Risk:** Placing all application containers on a flat bridge network enables lateral attack progression; a compromised web
  frontend can directly connect to backend database ports without traversing application-layer authentication or filtering
  controls.
- **Applicability:** All multi-container applications and multi-tier containerized environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. List all configured container networks on the host or cluster:
     `docker network ls`
  2. Inspect network memberships for running containers across tiers:
     `docker network inspect $(docker network ls -q) --format '{{.Name}}: {{range .Containers}}{{.Name}} {{end}}'`
  3. Verify that database containers and internal cache services reside exclusively on isolated backend networks not shared
     directly with internet-facing containers.
- **Expected Result:** Workloads are partitioned across tier-specific networks; frontends communicate with backends over dedicated
  intermediate networks, and backend databases reside on isolated internal networks.
- **Evidence:** Configuration definitions from compose files and network inspection command output transcripts.
- **Remediation:** Create dedicated user-defined networks (e.g., 'docker network create --driver bridge frontend-net' and 'docker
  network create --driver bridge backend-net'). Reconfigure container connections to enforce tier separation.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.2.2 — <https://asvs.owasp.org/>

### CTR-NETWORK-005 Cryptographic In-Transit Encryption for Overlay Network Traffic

- **Requirement:** Multi-host container overlay networks spanning physical or virtual host nodes MUST enforce cryptographic
  encryption in transit (such as IPSec, WireGuard encapsulation, or mutual TLS) for all inter-container packet flows traversing
  underlying host networks.
- **Security Objective:** Protect inter-container data in transit across multi-host environments against network sniffing,
  eavesdropping, and packet tampering.
- **Risk:** Unencrypted overlay networks transmit container payload data in plaintext across physical underlay network switches
  and cloud VPC backbones, exposing sensitive credentials and application data to network interception.
- **Applicability:** All multi-host container clusters utilizing overlay networking across Swarm, Kubernetes, or standalone
  clusters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect active Docker overlay network definitions for cryptographic encryption enablement:
     `docker network inspect $(docker network ls -f driver=overlay -q) --format '{{.Name}}: {{index .Options "encrypted"}}'`
  2. In Kubernetes clusters, verify CNI encryption status (e.g., Cilium WireGuard/IPSec or Calico WireGuard):
     `kubectl get daemonset -n kube-system -l k8s-app=cilium -o yaml | grep -i 'wireguard'`
  3. Verify that overlay encryption options evaluate to true or active across all cross-host network paths.
- **Expected Result:** Overlay network definitions explicitly configure cryptographic encryption (options include 'encrypted: ""'
  in Docker Swarm or active WireGuard/IPSec in Kubernetes CNI).
- **Evidence:** Network inspection output demonstrating encryption configuration in overlay network manifests.
- **Remediation:** Recreate overlay networks with the '--opt encrypted' flag in Docker Swarm ('docker network create --driver
  overlay --opt encrypted <name>'). In Kubernetes, enable transparent encryption in the active CNI plugin configuration.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.2.1 — <https://asvs.owasp.org/>

### CTR-NETWORK-006 Container Egress Traffic Filtering and External Access Restriction

- **Requirement:** Container runtimes and host packet filters MUST restrict outbound egress traffic from container networks.
  Containerized workloads MUST NOT possess unrestricted egress to external internet networks; outbound connections MUST be
  restricted to explicit destination CIDRs, domain names, and port sets required for application dependencies.
- **Security Objective:** Prevent command-and-control communication, unauthorized data exfiltration, and lateral scanning
  initiated by compromised containers.
- **Risk:** Default container bridges permit unrestricted outbound internet access, allowing compromised containers to download
  malicious payloads, establish reverse shells, join botnets, or exfiltrate databases.
- **Applicability:** All containerized production workloads across standalone engines and orchestrated clusters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect host iptables/nftables FORWARD rules governing container bridge interfaces:
     `iptables -L FORWARD -n -v | grep -E '(docker|cbr|br-)'`
  2. Attempt an unauthorized outbound connection from inside a test container to an external destination on a restricted port:
     `docker run --rm --net <app_network> curlimages/curl:latest curl -m 5 https://<restricted-destination-ip> 2>&1`
  3. Verify that outbound connections to unauthorized destinations are blocked by firewall rules or egress policies.
- **Expected Result:** Outbound egress filtering rules prevent arbitrary external connections from container network segments;
  egress is constrained to approved destination endpoints.
- **Evidence:** Iptables/nftables rule dumps and egress connection test outputs showing dropped packets.
- **Remediation:** Implement default-deny egress filtering on container bridge interfaces using host firewall rules or container
  network policies. Explicitly permit outbound connections only to required external API endpoints and package repositories.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.2.2 — <https://asvs.owasp.org/>

### CTR-NETWORK-007 Container Network Interface Spoofing and ARP Poisoning Protection

- **Requirement:** Container networking configurations MUST enforce MAC, IP, and ARP spoofing mitigations across all virtual
  container interfaces. Host network stacks and virtual switches MUST drop packets with spoofed source IP addresses, reject
  unauthorized ARP announcements, and disable promiscuous mode across all container bridge interfaces.
- **Security Objective:** Prevent containerized workloads from performing ARP poisoning, man-in-the-middle attacks, or IP spoofing
  against co-located containers or host interfaces.
- **Risk:** Without source address verification and ARP filtering, a compromised container can impersonate the default gateway or
  peer containers, intercepting sensitive inter-container network traffic.
- **Applicability:** All container hosts and virtual bridge networking infrastructures.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect host sysctl reverse path filtering settings for container network interfaces:
     `sysctl -a | grep -E 'net\.ipv4\.conf\.(all|default|docker0)\.rp_filter'`
  2. Verify that reverse path filtering (rp_filter) is set to 1 (strict) or 2 (loose):
     `sysctl net.ipv4.conf.all.rp_filter net.ipv4.conf.default.rp_filter`
  3. Inspect bridge interfaces to verify promiscuous mode is disabled for container virtual ethernet pairs:
     `ip link show | grep -i 'promisc'`
- **Expected Result:** Reverse path filtering is enabled (rp_filter >= 1) across all interfaces, and promiscuous mode is disabled
  on container veth and bridge interfaces.
- **Evidence:** Sysctl configuration output and ip link status command transcripts.
- **Remediation:** Configure 'net.ipv4.conf.all.rp_filter = 1' and 'net.ipv4.conf.default.rp_filter = 1' in
  /etc/sysctl.d/99-container-network.conf. Apply sysctl settings with 'sysctl --system'. Ensure bridge interfaces do not operate
  in promiscuous mode.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V15.2.5 — <https://asvs.owasp.org/>
