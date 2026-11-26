"""Generation of the MkDocs navigation file from the repository tree.

Licensed under the Apache License, Version 2.0.

The navigation is derived from the filesystem so that it cannot drift from the
content. Domain directories become top-level sections; each document inside a
domain is listed alphabetically; domain index pages are listed first.
"""

from __future__ import annotations

from pathlib import Path

from .model import SECURITY_DOMAINS

#: Human-readable titles for the top-level documentation domains.
DOMAIN_TITLES = {
    "00-overview": "Overview",
    "01-governance-risk": "01 · Governance, Risk & Compliance",
    "02-network-security": "02 · Network Security",
    "03-server-os-security": "03 · Server & OS Security",
    "04-web-application-security": "04 · Web Application Security",
    "05-api-web-services-security": "05 · API & Web Services Security",
    "06-database-security": "06 · Database Security",
    "07-cloud-security": "07 · Cloud Security",
    "08-container-orchestration-security": "08 · Container & Orchestration Security",
    "09-devsecops-security": "09 · DevSecOps & Software Development Security",
    "10-identity-access-security": "10 · Identity & Access Management",
    "11-data-privacy-security": "11 · Data Protection & Privacy",
    "12-cryptography-secrets": "12 · Cryptography & Secrets Management",
    "13-logging-monitoring": "13 · Logging, Monitoring & SIEM",
    "14-backup-disaster-recovery": "14 · Backup, Recovery & Disaster Recovery",
    "15-incident-response": "15 · Incident Response",
    "16-email-dns-domain-security": "16 · Email, DNS & Domain Security",
    "17-endpoint-security": "17 · Endpoint Security",
    "18-mobile-security": "18 · Mobile Security",
    "19-physical-security": "19 · Physical Security",
    "20-ai-security": "20 · Artificial Intelligence Security",
}

#: Titles for the non-domain top-level sections.
SECTION_TITLES = {
    "profiles": "Technology & Environment Profiles",
    "mappings": "Standards Mappings",
    "references": "Reference Registry",
    "templates": "Templates",
}

#: Overview pages that appear above the security domains, with their titles.
OVERVIEW_TITLES = {
    "00-overview/contributing-checklist.md": "Authoring a Checklist",
    "00-overview/roadmap.md": "Roadmap",
    "00-overview/phase-0-architecture.md": "Phase 0 Architecture",
}

#: The overview pages, in the order they should appear.
OVERVIEW_PAGES = (
    "00-overview/contributing-checklist.md",
    "00-overview/roadmap.md",
    "00-overview/phase-0-architecture.md",
)


def _yaml_quote(value: str) -> str:
    """Quote a value for safe inclusion in a YAML scalar context."""
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _yaml_title(value: str) -> str:
    """Return a YAML-safe title scalar, quoting only when syntax requires it."""
    if not value:
        return '""'
    needs_quote = (
        ": " in value
        or " #" in value
        or value[0] in ("-", "?", "[", "]", "{", "}", "#", "&", "*", "!", "|", ">", "'", '"', "%", "@", "`")
    )
    return _yaml_quote(value) if needs_quote else value


def _document_title(path: Path) -> str:
    """Return the level-one heading of a document, or a title derived from its name.

    The level-one heading is the document's own title, which is the one a reader
    sees in the site. Deriving a title from the file name instead produces
    poor labels — ``ids-ips-security.md`` becomes "Ids Ips Security" — so the
    heading is preferred and the file name is only a fallback.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return path.stem.replace("-", " ").title()
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            if title:
                return title
    return path.stem.replace("-", " ").title()


def _collect(root: Path, directory: str) -> list[tuple[str, str]]:
    """Return ``(title, relative_path)`` pairs for the documents in a directory.

    The path is relative to the documentation directory, because that is how
    MkDocs resolves a navigation entry.
    """
    base = root / directory
    if not base.is_dir():
        return []

    docs_dir = root / "docs"
    entries: list[tuple[str, str]] = []
    for path in sorted(base.rglob("*.md")):
        if path.name == "README.md":
            continue
        relative = path.relative_to(docs_dir).as_posix()
        entries.append((_document_title(path), relative))
    return entries


def build_nav_yaml(root: Path) -> str:
    """Return the YAML text for the MkDocs navigation implied by the tree.

    The output is intended to be pasted verbatim into the ``nav`` key of
    ``mkdocs.yml``, so it uses the same shape as the checked-in file: the
    overview pages first, the security domains as a single group, and the
    remaining sections after them.
    """
    lines: list[str] = []

    lines.append("# GENERATED FILE — do not edit by hand.")
    lines.append("# Regenerate with: py -3 scripts/build-nav.py --print")
    lines.append("- Home: index.md")
    lines.append("- Overview: 00-overview/index.md")

    for name in OVERVIEW_PAGES:
        target = root / "docs" / name
        if target.is_file():
            lines.append(f"- {_yaml_title(OVERVIEW_TITLES[name])}: {name}")

    lines.append("- Security Domains:")
    for domain in SECURITY_DOMAINS:
        title = DOMAIN_TITLES.get(domain, domain.replace("-", " ").title())
        entries = _collect(root, f"docs/{domain}")
        lines.append(f"  - {_yaml_title(title)}:")
        lines.append(f"      - Overview: {domain}/index.md")
        for entry_title, entry_path in entries:
            if entry_path.endswith("index.md"):
                continue
            lines.append(f"      - {_yaml_title(entry_title)}: {entry_path}")

    for directory, title in (
        ("docs/profiles", SECTION_TITLES["profiles"]),
        ("docs/mappings", SECTION_TITLES["mappings"]),
        ("docs/references", SECTION_TITLES["references"]),
    ):
        entries = _collect(root, directory)
        if not entries:
            continue
        lines.append(f"- {_yaml_title(title)}:")
        for entry_title, entry_path in entries:
            if entry_path.endswith("index.md"):
                lines.append(f"  - Overview: {entry_path}")
            else:
                lines.append(f"  - {_yaml_title(entry_title)}: {entry_path}")

    return "\n".join(lines) + "\n"


def navigation_problems(root: Path) -> list[str]:
    """Return the problems between the declared navigation and the content.

    MkDocs 1.6 does not support ``!include`` for the ``nav`` key, so the
    navigation is written directly in ``mkdocs.yml``. This function is the guard
    against drift between that declaration and the documentation tree.
    """
    import yaml

    from .workflows import _build_loader

    config_path = root / "mkdocs.yml"
    docs_dir = root / "docs"

    if not config_path.is_file():
        return ["mkdocs.yml not found"]
    if not docs_dir.is_dir():
        return ["docs/ not found"]

    with config_path.open("r", encoding="utf-8") as handle:
        config = yaml.load(handle, Loader=_build_loader())

    nav = (config or {}).get("nav")
    if not nav:
        return ["mkdocs.yml declares no 'nav'"]

    declared: set[str] = set()

    def walk(node) -> None:
        if isinstance(node, str):
            declared.add(node)
        elif isinstance(node, list):
            for item in node:
                walk(item)
        elif isinstance(node, dict):
            for value in node.values():
                walk(value)

    walk(nav)

    existing = {
        path.relative_to(docs_dir).as_posix()
        for path in docs_dir.rglob("*.md")
        if path.is_file()
    }

    excluded = {
        line.strip()
        for line in str((config or {}).get("not_in_nav") or "").splitlines()
        if line.strip() and not line.strip().startswith("#")
    }

    problems: list[str] = []
    for target in sorted(declared):
        if target.endswith(".md") and target not in existing:
            problems.append(f"navigation entry does not exist: {target}")
    for document in sorted(existing):
        if document not in declared and document not in excluded:
            problems.append(f"document is not in the navigation: {document}")
    return problems
