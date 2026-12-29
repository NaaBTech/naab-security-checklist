# SPDX-License-Identifier: Apache-2.0
"""Rendering of the human-readable source registry.

Licensed under the Apache License, Version 2.0.

The CSV file is the single source of truth. This module renders the Markdown
companion from it so the two cannot drift.
"""

from __future__ import annotations

from .model import ALLOWED_SOURCE_STATUSES
from .registry import SourceRecord

#: Publisher grouping used to organise the rendered registry.
PUBLISHER_GROUPS = (
    (
        "OWASP Foundation",
        (
            "OWASP Application Security Verification Standard",
            "OWASP Top 10",
            "OWASP API Security Top 10",
            "OWASP Web Security Testing Guide",
            "OWASP Mobile Application Security Verification Standard",
            "OWASP Mobile Application Security Testing Guide",
            "OWASP Mobile Application Security Weakness Enumeration",
            "OWASP Mobile Top 10",
            "OWASP Top 10 for LLM and GenAI Applications",
            "OWASP GenAI Security Project",
            "OWASP Cheat Sheet Series",
            "OWASP Top 10 Proactive Controls",
            "OWASP Top 10 CI/CD Security Risks",
        ),
    ),
    (
        "NIST",
        (
            "NIST Cybersecurity Framework",
            "NIST SP 800-53 Security and Privacy Controls",
            "NIST SP 800-53A Assessing Security and Privacy Controls",
            "NIST SP 800-61 Incident Response Recommendations",
            "NIST SP 800-218 Secure Software Development Framework",
            "NIST SP 800-218A Secure Software Development Practices for Cyber-AI",
            "NIST SP 800-207 Zero Trust Architecture",
            "NIST SP 800-52 Guidelines for TLS Implementations",
            "NIST SP 800-57 Key Management",
            "NIST SP 800-56A Key Establishment Schemes",
            "NIST SP 800-63 Digital Identity Guidelines",
            "NIST SP 800-63-4 Digital Identity Guidelines",
            "NIST SP 800-63B-4 Authentication and Authenticator Management",
            "NIST SP 800-63C-4 Federation and Assertions",
            "NIST SP 800-131A Transitioning Cryptographic Technologies",
            "NIST AI Risk Management Framework",
            "NIST AI RMF Generative AI Profile",
            "Systems Security and Privacy Engineering",
            "Cybersecurity Supply Chain Risk Management Practices",
            "NIST SP 800-41 Guidelines on Firewalls and Firewall Policy",
            "NIST SP 800-81-2 Secure Domain Name System (DNS) Deployment Guide",
            "NIST SP 800-81 Rev. 3 Secure Domain Name System (DNS) Deployment Guide",
            "NIST SP 800-177 Rev. 1 Trustworthy Email",
            "NIST SP 800-119 Guidelines for the Secure Deployment of IPv6",
            "NIST SP 800-153 Guidelines for Securing Wireless Local Area Networks",
            "NIST SP 800-115 Technical Guide to Information Security Testing and Assessment",
            "NIST SP 800-30 Guide for Conducting Risk Assessments",
            "NIST SP 800-37 Rev. 2 Risk Management Framework for Information Systems and Organizations",
            "NIST SP 800-39 Managing Information Security Risk",
            "NIST SP 800-123 Guide to General Server Security",
            "NIST SP 800-34 Contingency Planning Guide for Federal Information Systems",
            "NIST SP 800-40 Guide to Enterprise Patch Management Planning",
            "NIST SP 800-92 Guide to Computer Security Log Management",
            "NIST SP 800-145 The NIST Definition of Cloud Computing",
            "NIST SP 800-190 Application Container Security Guide",
            "NIST SP 800-77 Guide to IPsec VPNs",
            "FIPS 140-3 Security Requirements for Cryptographic Modules",
            "NIST SP 800-57 Part 2 Best Practices for Key Management Organizations",
            "NIST SP 800-90A Recommendation for Random Number Generation Using Deterministic Random Bit Generators",
            "NIST SP 800-132 Recommendation for Password-Based Key Derivation",
            "NIST SP 800-88 Guidelines for Media Sanitization",
            "NIST SP 800-86 Guide to Integrating Forensic Techniques into Incident Response",
            "NIST SP 800-101 Guidelines on Mobile Device Forensics",
            "NIST Privacy Framework",
            "NIST SP 800-122 Guide to Protecting the Confidentiality of Personally Identifiable Information (PII)",
            "NISTIR 8062 An Introduction to Privacy Engineering and Risk Management in Federal Systems",
            "NIST SP 800-226 Guidelines for Evaluating Differential Privacy Guarantees",
            "NIST SP 800-111 Guide to Storage Encryption Technologies for End User Devices",
            "NIST SP 800-124 Rev. 2 Guidelines for Managing the Security of Mobile Devices in the Enterprise",
            "NIST SP 800-167 Guide to Application Whitelisting",
            "NIST SP 800-83 Rev. 1 Guide to Malware Incident Prevention and Handling for Desktops and Laptops",
            "NIST SP 800-193 Platform Firmware Resiliency Guidelines",
        ),
    ),
    (
        "Center for Internet Security (CIS)",
        (
            "CIS Critical Security Controls",
            "CIS Benchmarks",
        ),
    ),
    (
        "IETF",
        (
            "IETF TLS 1.3 (RFC 9846)",
            "IETF Service Identity in TLS (RFC 9525)",
            "IETF Deprecating TLS 1.0 and TLS 1.1 (RFC 8996)",
            "IETF OAuth 2.0 Security BCP (RFC 9700)",
            "IETF OAuth 2.0 Framework (RFC 6749)",
            "IETF PKCE (RFC 7636)",
            "IETF mTLS for OAuth 2.0 (RFC 8705)",
            "IETF DPoP (RFC 9449)",
            "IETF Authorization Server Issuer Identification (RFC 9207)",
            "IETF OAuth 2.0 Authorization Server Metadata (RFC 8414)",
            "IETF OAuth 2.0 for Native Apps (RFC 8252)",
            "IETF JWT Best Current Practices (RFC 8725)",
            "IETF JSON Web Token (RFC 7519)",
            "IETF JWT Access Token Profile (RFC 9068)",
            "IETF Rich Authorization Requests (RFC 9396)",
            "IETF Resource Indicators (RFC 8707)",
            "IETF HTTP/3 (RFC 9114)",
            "IETF HTTP Semantics (RFC 9110)",
            "IETF The Sunset HTTP Header Field (RFC 8594)",
            "IETF The Deprecation HTTP Response Header Field (RFC 9745)",
            "IETF Certificate Transparency (RFC 6962)",
            "IETF DNSSEC Protocol (RFC 4033)",
            "IETF DNSSEC Resource Records (RFC 4034)",
            "IETF RFC 4035 Protocol Modifications for the DNS Security Extensions",
            "IETF RFC 8499 DNS Terminology",
            "IETF RFC 7858 Specification for DNS over Transport Layer Security (TLS)",
            "IETF RFC 8484 DNS Queries over HTTPS (DoH)",
            "IETF RFC 8659 DNS Certification Authority Authorization (CAA) Resource Record",
            "IETF RFC 6376 DomainKeys Identified Mail (DKIM) Signatures",
            "IETF DMARC (RFC 7489)",
            "IETF RFC 7208 Sender Policy Framework (SPF) for Authorizing Use of Domains in Email, Version 1",
            "IETF RFC 7671 The DNS-Based Authentication of Named Entities (DANE) Protocol: Updates and Operational Guidance",
            "IETF RFC 8945 Secret Key Transaction Authentication for DNS (TSIG)",
            "IETF URI Generic Syntax (RFC 3986)",
            "IETF Key words for use in RFCs (RFC 2119)",
            "IETF TLS 1.3 (RFC 8446)",
            "IETF OAuth 2.0 Token Revocation (RFC 7009)",
            "IETF JSON Web Signature (RFC 7515)",
            "IETF JSON Web Encryption (RFC 7516)",
            "IETF JSON Web Key (RFC 7517)",
            "IETF RFC 2104 HMAC: Keyed-Hashing for Message Authentication",
            "IETF JSON Web Algorithms (RFC 7518)",
            "IETF Additional HTTP Status Codes (RFC 6585)",
            "IETF RFC 9116 A File Format to Aid in Security Vulnerability Disclosure",
            "IETF RFC 1918 Address Allocation for Private Internets",
            "IETF RFC 6598 IANA-Reserved IPv4 Prefix for Shared Address Space",
            "IETF RFC 4291 IP Version 6 Addressing Architecture",
            "IETF RFC 4632 Classless Inter-domain Routing (CIDR): The Internet Address Assignment and Aggregation Plan",
            "IETF RFC 5735 Special Use IPv4 Addresses",
            "IETF RFC 6888 Common Requirements for Carrier-Grade NATs (CGNs)",
            "IETF RFC 4890 Recommendations for Filtering ICMPv6 Messages in Firewalls",
            "IETF RFC 6980 Security Implications of IPv6 Fragmentation with IPv6 Neighbor Discovery",
            "IETF RFC 7126 Recommendations on Filtering of IPv4 Packets Containing IPv4 Options",
            "IETF RFC 3041 Privacy Extensions for Stateless Address Autoconfiguration in IPv6",
            "IETF RFC 8981 Temporary Address Extensions for Stateless Address Autoconfiguration in IPv6",
            "IETF RFC 8201 Path MTU Discovery for IP version 6",
            "IETF RFC 4443 Internet Control Message Protocol (ICMPv6) for the Internet Protocol Version 6 (IPv6) Specification",
            "IETF RFC 826 An Ethernet Address Resolution Protocol (ARP)",
            "IETF RFC 5227 IPv4 Address Conflict Detection",
            "IETF RFC 2131 Dynamic Host Configuration Protocol",
            "IETF RFC 8415 Dynamic Host Configuration Protocol for IPv6 (DHCPv6)",
            "IETF RFC 3225 Indicating Resolver Support of DNSSEC",
            "IETF RFC 5905 Network Time Protocol Version 4: Protocol and Algorithms Specification",
            "IETF RFC 8915 Network Time Security for the Network Time Protocol",
            "IETF RFC 9325 Recommendations for Secure Use of Transport Layer Security (TLS) and Datagram Transport Layer Security (DTLS)",
            "IETF RFC 7457 Summarizing Known Attacks on Transport Layer Security (TLS) and Datagram TLS (DTLS)",
            "IETF RFC 4732 Internet Denial-of-Service Considerations",
            "IETF RFC 8782 Distributed Denial-of-Service Open Threat Signaling (DOTS) Signal Channel Specification",
            "IETF RFC 2328 OSPF Version 2",
            "IETF RFC 5709 OSPFv2 HMAC-SHA Cryptographic Authentication",
            "IETF RFC 2385 Protection of BGP Sessions via the TCP MD5 Signature Option",
            "IETF RFC 7454 BGP Operations and Security",
            "IETF RFC 2453 RIP Version 2",
            "IETF RFC 4253 The Secure Shell (SSH) Transport Layer Protocol",
            "IETF RFC 4252 The Secure Shell (SSH) Authentication Protocol",
            "IETF RFC 4254 The Secure Shell (SSH) Connection Protocol",
            "IETF RFC 8332 Use of RSA Keys with SHA-256 and SHA-512 in the Secure Shell (SSH) Protocol",
            "IETF RFC 6242 Using the NETCONF Protocol over Secure Shell (SSH)",
            "IETF RFC 3411 An Architecture for Describing Simple Network Management Protocol (SNMP) Management Frameworks",
            "IETF RFC 3414 User-based Security Model (USM) for version 3 of the Simple Network Management Protocol (SNMPv3)",
            "IETF RFC 3415 View-based Access Control Model (VACM) for the Simple Network Management Protocol (SNMP)",
            "IETF RFC 7860 HMAC-SHA-2 Authentication Protocols in User-Based Security Model (USM) for SNMPv3",
            "IETF RFC 8907 The Terminal Access Controller Access-Control System Plus (TACACS+) Protocol",
            "IETF RFC 2865 Remote Authentication Dial-In User Service (RADIUS)",
            "IETF RFC 2866 RADIUS Accounting",
            "IETF RFC 5176 Dynamic Authorization Extensions to Remote Authentication Dial In User Service (RADIUS)",
            "IETF RFC 6614 Transport Layer Security (TLS) Encryption for RADIUS",
            "IETF RFC 3162 RADIUS and IPv6",
            "IETF RFC 4120 The Kerberos Network Authentication Service (V5)",
            "IETF RFC 4511 Lightweight Directory Access Protocol (LDAP): The Protocol",
            "IETF RFC 4301 Security Architecture for the Internet Protocol",
            "IETF RFC 4302 IP Authentication Header",
            "IETF RFC 4303 IP Encapsulating Security Payload (ESP)",
            "IETF RFC 4868 Using HMAC-SHA-256, HMAC-SHA-384, and HMAC-SHA-512 with IPsec",
            "IETF RFC 7634 ChaCha20, Poly1305, and Their Use in the Internet Key Exchange Protocol (IKE) and IPsec",
            "IETF RFC 8702 Use of the SHAKE One-Way Hash Functions in the Cryptographic Message Syntax (CMS)",
            "IETF RFC 8555 Automatic Certificate Management Environment (ACME)",
            "IETF RFC 5424 The Syslog Protocol",
            "IETF RFC 5425 Transport Layer Security (TLS) Transport Mapping for Syslog",
            "IETF RFC 4086 Randomness Requirements for Security",
            "IETF RFC 5280 Internet X.509 Public Key Infrastructure Certificate and CRL Profile",
            "IETF RFC 5321 Simple Mail Transfer Protocol",
            "IETF RFC 3207 SMTP Service Extension for Secure SMTP over Transport Layer Security",
            "IETF RFC 6409 Message Submission for Mail",
            "IETF RFC 8314 Cleartext Considered Obsolete: Use of Transport Layer Security (TLS) for Email Submission and Access",
            "IETF RFC 8301 Cryptographic Algorithm and Key Usage Update to DomainKeys Identified Mail (DKIM)",
            "IETF RFC 8463 A New Cryptographic Signature Method for DomainKeys Identified Mail (DKIM)",
            "IETF RFC 9989 Domain-Based Message Authentication, Reporting, and Conformance (DMARC)",
            "IETF RFC 9990 Domain-Based Message Authentication, Reporting, and Conformance (DMARC) Aggregate Reporting",
            "IETF RFC 9991 Domain-Based Message Authentication, Reporting, and Conformance (DMARC) Failure Reporting",
            "IETF RFC 8461 SMTP MTA Strict Transport Security (MTA-STS)",
            "IETF RFC 8460 SMTP TLS Reporting",
            "IETF RFC 7672 SMTP Security via Opportunistic DNS-Based Authentication of Named Entities (DANE) Transport Layer Security (TLS)",
            "IETF RFC 8617 The Authenticated Received Chain (ARC) Protocol",
            "IETF RFC 8601 Message Header Field for Indicating Message Authentication Status",
            "IETF RFC 9499 DNS Terminology",
            "IETF RFC 9156 DNS Query Name Minimisation to Improve Privacy",
            "IETF RFC 9250 DNS over Dedicated QUIC Connections",
            "IETF RFC 9364 DNS Security Extensions (DNSSEC)",
            "IETF RFC 8624 Algorithm Implementation Requirements and Usage Guidance for DNSSEC",
            "IETF RFC 9904 DNSSEC Cryptographic Algorithm Recommendation Update Process",
            "IETF RFC 9905 Deprecating the Use of SHA-1 in DNSSEC Signature Algorithms",
            "IETF RFC 5155 DNS Security (DNSSEC) Hashed Authenticated Denial of Existence",
            "IETF RFC 9276 Guidance for NSEC3 Parameter Settings",
            "IETF RFC 7344 Automating DNSSEC Delegation Trust Maintenance",
            "IETF RFC 9162 Certificate Transparency Version 2.0",
        ),
    ),
    (
        "IEEE, OASIS, OpenID, and Open Standards",
        (
            "ISO/IEC/IEEE 8802-1Q:2024 Bridges and Bridged Networks (adoption of IEEE Std 802.1Q-2022)",
            "IEEE 802.1 Working Group 802.1Q-2022 Revision",
            "IEEE Std 802.1X Port-Based Network Access Control",
            "OpenID Connect Core 1.0",
            "OpenID Connect Discovery 1.0",
            "OpenID Connect RP-Initiated Logout 1.0",
            "OpenID Connect Front-Channel Logout 1.0",
            "OpenID Connect Back-Channel Logout 1.0",
            "OpenAPI Specification",
            "JSON Schema Specification",
            "OASIS Static Analysis Results Interchange Format (SARIF)",
            "System Package Data Exchange (SPDX) Specification",
            "CycloneDX Specification",
            "W3C Web Authentication (WebAuthn)",
            "FIDO Alliance Specifications and CTAP2",
        ),
    ),
    (
        "Supply Chain, Runtime, and Toolchain Frameworks",
        (
            "Supply-chain Levels for Software Artifacts (SLSA)",
            "Sigstore Documentation",
            "in-toto Supply Chain Security Framework",
            "OpenSSF Scorecard",
            "Falco Documentation",
            "MITRE ATLAS (Adversarial Threat Landscape for Artificial-Intelligence Systems)",
            "Git Documentation",
            "GitHub Documentation",
        ),
    ),
    (
        "Operating System, Container, and Cloud Vendors",
        (
            "Kernel.org and Linux Distribution Security Documentation",
            "Microsoft Windows Security Documentation",
            "Apple Platform Security Guide",
            "Apple DeviceCheck — Establishing Your App's Integrity",
            "Apple DeviceCheck — Validating Apps That Connect to Your Server",
            "Android Developers Security and Privacy Documentation",
            "Android Open Source Project Platform Security Documentation",
            "Google Play Integrity API Documentation",
            "Docker Documentation",
            "Kubernetes Documentation",
            "AWS Security Documentation",
            "Microsoft Azure Security Documentation",
            "Google Cloud Security Documentation",
        ),
    ),
    (
        "Database Vendors",
        (
            "PostgreSQL Documentation",
            "MySQL Reference Manual",
            "MariaDB Documentation",
            "Microsoft SQL Server Security Documentation",
            "Oracle Database Security Guide",
            "MongoDB Security Documentation",
        ),
    ),
    (
        "Network Equipment Vendors",
        (
            "Cisco Catalyst 9300 VLAN Configuration Guide, Cisco IOS XE Dublin 17.12.x",
            "Cisco Catalyst 9300 Layer 2 Configuration Guide, Configuring Optional Spanning-Tree Features, Cisco IOS XE Dublin 17.12.x",
            "Cisco Catalyst 9300 Interface and Hardware Components Configuration Guide, Configuring Interface Characteristics, Cisco IOS XE Dublin 17.12.x",
            "Cisco Catalyst 9300 Security Configuration Guide, Port Security, Cisco IOS XE Dublin 17.12.x",
            "Cisco Nexus 9000 Series NX-OS Layer 2 Switching Configuration Guide, Configuring STP Extensions, Release 10.6(x)",
            "Cisco Understand Spanning Tree PortFast and BPDU Guard Features",
            "Cisco Catalyst 9000 Series Switches Deployment Guide",
            "Juniper interface (BPDU Blocking) — Junos OS CLI reference",
            "Juniper Understanding BPDU Protection for STP, RSTP, and MSTP on EX Series Switches",
            "Juniper Configuring RSTP — Junos OS",
            "Juniper Switch Configuration Best Practices — Mist",
            "Cisco Catalyst 9300 VLAN Configuration Guide, Configuring VLANs, Cisco IOS XE Dublin 17.12.x",
            "Cisco Catalyst 9300 VLAN Configuration Guide, Configuring VLAN Trunks, Cisco IOS XE Dublin 17.12.x",
            "Cisco Catalyst 9300 VLAN Configuration Guide, Configuring Private VLANs, Cisco IOS XE Dublin 17.12.x",
        ),
    ),
    (
        "Domain Governance and Messaging Security Bodies",
        (
            "ICANN SSAC SAC044 A Registrant's Guide to Protecting Domain Name Registration Accounts",
            "M3AAWG Published Documents and Best Practices",
        ),
    ),
    (
        "Statutory and Regulatory Texts (Reference Only)",
        (
            "Regulation (EU) 2016/679 (General Data Protection Regulation)",
        ),
    ),
)


def _escape(value: str) -> str:
    """Escape a value for inclusion in a Markdown table cell.

    Registry fields are data, not Markdown: a value must not be able to
    break out of its cell (``|``, newline), open a code span (backtick),
    or inject a link/image (``[text](url)``). Brackets are always
    escaped, which alone neutralises link syntax; the parenthesis of a
    ``](`` sequence is escaped as well. Parentheses elsewhere are left
    alone — they are inert without brackets, and escaping them would
    rewrite the many legitimate source names that contain them
    (``… (DNS) Deployment Guide``) and churn the generated registry.
    """
    text = value or ""
    text = text.replace("\\", "\\\\")
    text = text.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
    text = text.replace("|", "\\|")
    # Entity form: a backslash-escaped backtick is literal inside the
    # code span the status cell is wrapped in, while &#96; is inert in
    # both plain and code-span contexts.
    text = text.replace("`", "&#96;")
    text = text.replace("[", "\\[").replace("]", "\\]")
    text = text.replace("\\](", "\\]\\(")
    return text


def _escape_url(url: str) -> str:
    """Return ``url`` safe as a Markdown link destination in a table cell.

    Characters that would terminate the destination or the cell —
    whitespace, ``<>{}`` angle/brace delimiters, parentheses, pipe,
    backtick, quotes and backslash (which browsers read as ``/``) —
    are percent-encoded. Brackets are kept: an IPv6 literal needs
    them, and the angle-bracket form used when any special character
    is present keeps them unambiguous.
    """
    encoded = []
    for char in url or "":
        if char in ' \t\r\n<>()|{}`"\\':
            encoded.append("".join(f"%{byte:02X}" for byte in char.encode()))
        else:
            encoded.append(char)
    result = "".join(encoded)
    if any(char in result for char in "[]"):
        result = f"<{result}>"
    return result


def _wrap(text: str, width: int = 96, indent: str = "") -> list[str]:
    """Soft-wrap ``text`` to ``width`` characters.

    Markdown joins consecutive lines within a paragraph, so a soft-wrapped
    paragraph renders identically to an unwrapped one. It keeps the generated
    file within the repository's line-length limit.
    """
    words = text.split()
    if not words:
        return [indent.rstrip()]
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and len(indent) + len(candidate) > width:
            lines.append(indent + current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(indent + current)
    return lines


def _bullet(text: str, width: int = 96) -> list[str]:
    """Return a wrapped Markdown list item."""
    wrapped = _wrap(text, width=width, indent="  ")
    if not wrapped:
        return []
    first = wrapped[0].lstrip()
    rest = wrapped[1:]
    return [f"- {first}", *rest]


def _render_table(sources: list[SourceRecord]) -> list[str]:
    """Render one table row per source."""
    lines = [
        "| Source | Version | Published | Verified | Status | Licence |",
        "|---|---|---|---|---|---|",
    ]
    for source in sources:
        # Percent-encode anything that would break the Markdown link
        # destination or the table cell; brackets in the link text are
        # escaped by _escape so they cannot terminate the link label.
        url = _escape_url(source.canonical_url)
        link_name = _escape(source.name)
        lines.append(
            "| [{name}]({url}) | {version} | {published} | {verified} | `{status}` | {license} |".format(
                name=link_name,
                url=url,
                version=_escape(source.current_version) or "—",
                published=_escape(source.publication_date) or "—",
                verified=_escape(source.verification_date) or "—",
                status=_escape(source.status),
                license=_escape(source.license),
            )
        )
    return lines


def build_source_markdown(sources: list[SourceRecord]) -> str:
    """Render the full human-readable source registry.

    Sources are grouped by name, but every record is rendered: when two
    sources share a name (the validator flags that as an error, but
    generation must not hide it), both rows appear — keeping only the
    last one per name would silently drop a registered source while
    the footer still claimed it was listed.
    """
    by_name: dict[str, list[SourceRecord]] = {}
    for source in sources:
        by_name.setdefault(source.name, []).append(source)

    lines: list[str] = []
    lines.append("# Source Registry")
    lines.append("")
    lines.append(
        "**This file is generated from "
        "[`source-registry.csv`](source-registry.csv), which is the single source of "
        "truth.** Regenerate it with:"
    )
    lines.append("")
    lines.append("```text")
    lines.append("py -3 scripts/build-registry.py --sources")
    lines.append("```")
    lines.append("")
    lines.extend(
        _wrap(
            "Every standard referenced by a checklist control is recorded here with "
            "its current version, publication date, the date it was last verified "
            "against the publisher, its lifecycle status, its canonical URL and its "
            "license."
        )
    )
    lines.append("")
    lines.append("## Lifecycle status")
    lines.append("")
    lines.append("| Status | Meaning |")
    lines.append("|---|---|")
    lines.append(
        "| `stable` | The current published version. Safe to cite as normative. |"
    )
    lines.append(
        "| `draft` | A draft or initial public draft. Cite with the draft status stated. |"
    )
    lines.append(
        "| `archived` | Superseded but retained by the publisher. Do not cite as current. |"
    )
    lines.append(
        "| `deprecated` | Explicitly deprecated by the publisher. Cite only to explain history. |"
    )
    lines.append(
        "| `obsolete` | Obsoleted by a successor. Historical reference only. |"
    )
    lines.append(
        "| `under-review` | Currently under revision by the publisher. Cite, but state the status. |"
    )
    lines.append("")

    for group_name, member_names in PUBLISHER_GROUPS:
        group_sources = [
            record
            for name in member_names
            for record in by_name.get(name, [])
        ]
        if not group_sources:
            continue
        lines.append(f"## {group_name}")
        lines.append("")
        lines.extend(_render_table(group_sources))
        lines.append("")

    assigned = {
        name
        for _, names in PUBLISHER_GROUPS
        for name in names
        if name in by_name
    }
    remaining = [
        source for source in sources if source.name not in assigned
    ]
    if remaining:
        lines.append("## Other registered sources")
        lines.append("")
        lines.extend(_render_table(remaining))
        lines.append("")

    lines.append("## Notes")
    lines.append("")
    lines.extend(
        _bullet(
            "Sources are cited by identifier and version, never reproduced. The full "
            "third-party attribution record, including redistribution restrictions, "
            "is in `THIRD_PARTY_NOTICES.md` at the repository root."
        )
    )
    lines.extend(
        _bullet(
            "A source whose status is not `stable` may still be cited, but the "
            "control's reference line states the status. Citing a superseded source "
            "as though it were current is a finding."
        )
    )
    lines.extend(
        _bullet(
            "Each OWASP project was verified individually. OWASP resources do **not** "
            "all carry identical license terms, and the license recorded for each is "
            "the one verified at the source."
        )
    )
    lines.extend(
        _bullet(
            "CIS Benchmarks are product- and date-specific. No benchmark version "
            "number is asserted anywhere in this repository unless it was verified on "
            "the CIS site at authoring time."
        )
    )
    lines.append("")
    lines.append(
        f"*{len(sources)} sources registered. "
        f"Allowed status values: {', '.join(ALLOWED_SOURCE_STATUSES)}.*"
    )
    lines.append("")

    return "\n".join(lines)
