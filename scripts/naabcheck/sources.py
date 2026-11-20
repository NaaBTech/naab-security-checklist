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
            "OWASP Top 10 for LLM and GenAI Applications",
            "OWASP Cheat Sheet Series",
            "OWASP Top 10 Proactive Controls",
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
            "NIST AI 600-1 Generative AI Profile",
            "NIST SP 800-160 Systems Security and Privacy Engineering",
            "NIST SP 800-161 Cybersecurity Supply Chain Risk Management Practices",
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
            "IETF HTTP/3 (RFC 9101)",
            "IETF HTTP Semantics (RFC 9110)",
            "IETF The Sunset HTTP Header Field (RFC 8594)",
            "IETF The Deprecation HTTP Response Header Field (RFC 9745)",
            "IETF Certificate Transparency (RFC 6962)",
            "IETF DNSSEC Protocol (RFC 4033)",
            "IETF DNSSEC Resource Records (RFC 4034)",
            "IETF SPF (RFC 6376)",
            "IETF DMARC (RFC 7489)",
            "IETF DANE (RFC 7208)",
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
        ),
    ),
    (
        "OpenID Foundation",
        (
            "OpenID Connect Core 1.0",
            "OpenID Connect Discovery 1.0",
            "OpenID Connect RP-Initiated Logout 1.0",
            "OpenID Connect Front-Channel Logout 1.0",
            "OpenID Connect Back-Channel Logout 1.0",
        ),
    ),
    (
        "OpenAPI Initiative",
        (
            "OpenAPI Specification",
        ),
    ),
    (
        "Vendor documentation",
        (
            "Kernel.org and Linux Distribution Security Documentation",
            "Microsoft Windows Security Documentation",
            "Docker Documentation",
            "Kubernetes Documentation",
            "AWS Security Documentation",
            "Microsoft Azure Security Documentation",
            "Google Cloud Security Documentation",
            "PostgreSQL Documentation",
            "MySQL Reference Manual",
            "MariaDB Documentation",
            "Microsoft SQL Server Security Documentation",
            "Oracle Database Security Guide",
            "MongoDB Security Documentation",
        ),
    ),
)


def _escape(value: str) -> str:
    """Escape a value for inclusion in a Markdown table cell."""
    return (value or "").replace("|", "\\|").replace("\n", " ")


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
        lines.append(
            "| [{name}]({url}) | {version} | {published} | {verified} | `{status}` | {license} |".format(
                name=_escape(source.name),
                url=source.canonical_url,
                version=_escape(source.current_version) or "—",
                published=_escape(source.publication_date) or "—",
                verified=_escape(source.verification_date) or "—",
                status=_escape(source.status),
                license=_escape(source.license),
            )
        )
    return lines


def build_source_markdown(sources: list[SourceRecord]) -> str:
    """Render the full human-readable source registry."""
    by_name = {source.name: source for source in sources}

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
            by_name[name] for name in member_names if name in by_name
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
