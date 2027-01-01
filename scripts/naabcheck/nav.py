# SPDX-License-Identifier: Apache-2.0
"""Generation of the MkDocs navigation file from the repository tree.

Licensed under the Apache License, Version 2.0.

The navigation is derived from the filesystem so that it cannot drift from the
content. Domain directories become top-level sections; each document inside a
domain is listed alphabetically; domain index pages are listed first.
"""

from __future__ import annotations

import re
from functools import lru_cache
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
}

#: Overview pages that appear above the security domains, with their titles,
#: in the order they should appear. The page order is derived from this
#: mapping so the two can never drift apart (a page added to one list but
#: not the other previously crashed the generator with a KeyError).
OVERVIEW_TITLES = {
    "00-overview/control-explorer.md": "Control Explorer",
    "00-overview/contributing-checklist.md": "Authoring a Checklist",
    "00-overview/roadmap.md": "Roadmap",
    "00-overview/phase-0-architecture.md": "Phase 0 Architecture",
}

#: The overview pages, in the order they should appear.
OVERVIEW_PAGES = tuple(OVERVIEW_TITLES)

#: Maximum number of files one ``not_in_nav``/``exclude_docs`` pattern
#: may match. Beyond this the pattern is a switch-off switch for the
#: navigation checker rather than a deliberate exclusion list.
MAX_EXCLUDED_PER_PATTERN = 25


def _yaml_quote(value: str) -> str:
    """Quote a value for safe inclusion in a YAML scalar context.

    Control characters are emitted as escapes: a literal tab or control
    byte inside a double-quoted YAML scalar is a scanner error, and the
    Unicode line separators U+2028/U+2029 and NEL U+0085 are YAML line
    breaks that would split the scalar across lines.
    """
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    parts: list[str] = []
    for char in escaped:
        code = ord(char)
        if code < 0x20 or 0x7F <= code <= 0x9F:
            parts.append(f"\\x{code:02X}")
        elif code in (0x2028, 0x2029, 0xFEFF):
            parts.append(f"\\u{code:04X}")
        else:
            parts.append(char)
    return '"' + "".join(parts) + '"'


#: Plain scalars YAML would read back as a non-string (bool/null/number/date
#: under both YAML 1.1 resolvers — PyYAML — and YAML 1.2: hex/octal ints,
#: underscore-grouped numbers, .inf/.nan, y/n booleans, timestamps).
_YAML_NON_STRING_RE = re.compile(
    r"(?:true|false|null|~|yes|no|on|off|y|n)"
    r"|-?(?:0|[1-9][0-9_]*)(?:\.[0-9_]*)?(?:[eE][+-]?[0-9]+)?"
    r"|0x[0-9a-fA-F_]+"
    r"|0o[0-7_]+"
    r"|[+-]?\.(?:inf|Inf|INF)"
    r"|\.(?:nan|NaN|NAN)"
    r"|\d{4}-\d{2}-\d{2}(?:[Tt ]\d{2}:\d{2}.*)?",
    re.IGNORECASE,
)


def _yaml_title(value: str) -> str:
    """Return a YAML-safe title scalar, quoting whenever syntax requires it.

    Beyond ``": "``/``" #"``/leading indicators, titles containing tab or
    control characters must be quoted (an unquoted tab is a YAML scanner
    error that would make the whole generated nav unparseable), and titles
    that YAML would read back as bool/null/number/date must be quoted so
    they round-trip as strings.
    """
    if not value:
        return '""'
    needs_quote = (
        ": " in value
        or " #" in value
        or value != value.strip()
        or value.endswith(":")
        or any(
            ord(char) < 0x20
            or 0x7F <= ord(char) <= 0x9F
            or ord(char) in (0x2028, 0x2029, 0xFEFF)
            for char in value
        )
        # A leading comma is a flow-sequence indicator; unquoted it is
        # at best ambiguous to YAML parsers in flow context.
        or value[0] in ("-", "?", "[", "]", "{", "}", "#", "&", "*", "!", "|", ">", "'", '"', "%", "@", "`", ",")
        or _YAML_NON_STRING_RE.fullmatch(value.strip()) is not None
    )
    return _yaml_quote(value) if needs_quote else value


def _document_title(path: Path) -> str:
    """Return the level-one heading of a document, or a title derived from its name.

    The level-one heading is the document's own title, which is the one a reader
    sees in the site. Deriving a title from the file name instead produces
    poor labels — ``ids-ips-security.md`` becomes "Ids Ips Security" — so the
    heading is preferred and the file name is only a fallback.

    Results are memoised per ``(path, size, mtime_ns)``: a nav check reads
    every document title twice (generation and title verification), and
    the key still invalidates if the file changes between runs.
    """
    try:
        stat = path.stat()
        return _document_title_cached(str(path), stat.st_size, stat.st_mtime_ns)
    except OSError:
        return _document_title_uncached(path)


@lru_cache(maxsize=None)
def _document_title_cached(path_str: str, _size: int, _mtime_ns: int) -> str:
    return _document_title_uncached(Path(path_str))


def _document_title_uncached(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return path.stem.replace("-", " ").title()
    lines = text.splitlines()
    # Skip a leading YAML front-matter block so a `# comment` inside it is
    # never mistaken for the document title.
    start = 0
    if lines and lines[0].strip() == "---":
        for index in range(1, min(len(lines), 512)):
            if lines[index].strip() in ("---", "..."):
                start = index + 1
                break
    in_fence = False
    fence_marker = ""
    previous = ""
    for line in lines[start:]:
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            marker = stripped[:3]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
            continue
        if in_fence:
            continue
        atx = re.match(r"^\s{0,3}#\s+(.+?)\s*#*\s*$", line)
        if atx and atx.group(1).strip():
            return atx.group(1).strip()
        if previous and re.match(r"^\s*=+\s*$", line):
            return previous.strip()
        if stripped:
            previous = line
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
        relative = path.relative_to(docs_dir).as_posix()
        # README.md files are directory indexes on GitHub, not nav pages —
        # with one deliberate exception: the vendored-artefact provenance
        # page is published content linked from the references index, so
        # it belongs in the navigation like any other page.
        if path.name == "README.md" and relative != "references/vendor/README.md":
            continue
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
    # Index entries are emitted only for files that exist: generating a
    # navigation entry for a missing index would produce a broken nav
    # instead of surfacing the real problem (the missing file).
    if (root / "docs" / "index.md").is_file():
        lines.append(f"- Home: {_yaml_quote('index.md')}")
    if (root / "docs" / "00-overview" / "index.md").is_file():
        lines.append(f"- Overview: {_yaml_quote('00-overview/index.md')}")

    for name in OVERVIEW_PAGES:
        target = root / "docs" / name
        if target.is_file():
            lines.append(f"- {_yaml_title(OVERVIEW_TITLES[name])}: {_yaml_quote(name)}")

    domain_lines: list[str] = []
    for domain in SECURITY_DOMAINS:
        title = DOMAIN_TITLES.get(domain, domain.replace("-", " ").title())
        entries = _collect(root, f"docs/{domain}")
        has_index = (root / "docs" / domain / "index.md").is_file()
        if not entries and not has_index:
            # A domain with no documents and no index would otherwise be
            # emitted as an empty (null) nav section.
            continue
        domain_lines.append(f"  - {_yaml_title(title)}:")
        if has_index:
            domain_lines.append(f"      - Overview: {_yaml_quote(domain + '/index.md')}")
        for entry_title, entry_path in entries:
            if Path(entry_path).name == "index.md":
                continue
            domain_lines.append(f"      - {_yaml_title(entry_title)}: {_yaml_quote(entry_path)}")
    if domain_lines:
        # No Security Domains header at all when no domain produced
        # entries — a bare header would parse as a null section.
        lines.append("- Security Domains:")
        lines.extend(domain_lines)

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
            if Path(entry_path).name == "index.md":
                lines.append(f"  - Overview: {_yaml_quote(entry_path)}")
            else:
                lines.append(f"  - {_yaml_title(entry_title)}: {_yaml_quote(entry_path)}")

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

    try:
        with config_path.open("r", encoding="utf-8") as handle:
            config = yaml.load(handle, Loader=_build_loader())
    except (yaml.YAMLError, OSError, UnicodeDecodeError, RecursionError) as error:
        return [f"mkdocs.yml cannot be parsed: {error}"]

    if not isinstance(config, dict):
        return ["mkdocs.yml is not a mapping"]

    nav = config.get("nav")
    if not nav:
        return ["mkdocs.yml declares no 'nav'"]
    if not isinstance(nav, list):
        return ["mkdocs.yml 'nav' is not a list"]

    problems: list[str] = []

    def collect(node, *, validate: bool = True) -> tuple[list[str], list[tuple[str, str]]]:
        """Collect ``(targets, (title, target) pairs)`` in document order.

        With ``validate``, malformed node shapes are recorded as
        problems instead of being silently skipped: a non-string leaf
        (``- 42``), a non-string title, an empty section (``- Section:``
        or ``- Section: []``) and an empty target would otherwise drop
        entries from every later comparison without a trace.
        """
        targets: list[str] = []
        pairs: list[tuple[str, str]] = []
        if isinstance(node, str):
            if validate and not node.strip():
                problems.append("navigation entry has an empty target")
            else:
                targets.append(node)
        elif isinstance(node, list):
            if validate and not node:
                problems.append("navigation contains an empty section")
            for item in node:
                sub_targets, sub_pairs = collect(item, validate=validate)
                targets.extend(sub_targets)
                pairs.extend(sub_pairs)
        elif isinstance(node, dict):
            if validate and not node:
                problems.append("navigation contains an empty section")
            for key, value in node.items():
                if validate and not isinstance(key, str):
                    problems.append(
                        f"navigation title {key!r} is not a string "
                        f"({type(key).__name__})"
                    )
                if isinstance(value, str):
                    if validate and not value.strip():
                        problems.append(
                            f"navigation entry '{key}' has an empty target"
                        )
                    else:
                        targets.append(value)
                        pairs.append((str(key), value))
                elif value is None or value == []:
                    if validate:
                        problems.append(
                            f"navigation section '{key}' is empty"
                        )
                elif isinstance(value, (list, dict)):
                    sub_targets, sub_pairs = collect(value, validate=validate)
                    targets.extend(sub_targets)
                    pairs.extend(sub_pairs)
                elif validate:
                    problems.append(
                        f"navigation entry '{key}' has an invalid target "
                        f"{value!r} ({type(value).__name__}); expected a "
                        "path string or a section list"
                    )
        elif validate:
            problems.append(
                f"navigation entry {node!r} is not a string, list or "
                f"mapping ({type(node).__name__})"
            )
        return targets, pairs

    declared, declared_pairs = collect(nav)

    # Anchors do not change which document an entry points at, and external
    # URLs (any scheme) are not repository documents at all.
    def _is_external_target(target: str) -> bool:
        return re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) is not None

    declared_targets = [
        target.split("#", 1)[0]
        for target in declared
        if not _is_external_target(target) and target.split("#", 1)[0]
    ]

    existing = {
        path.relative_to(docs_dir).as_posix()
        for path in docs_dir.rglob("*.md")
        if path.is_file()
    }

    def _excluded_patterns(value) -> list[str]:
        # MkDocs accepts ``not_in_nav`` as a block scalar or as a list; both
        # forms (and glob patterns within them) exclude documents.
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return [
            line.strip()
            for line in str(value).splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]

    import fnmatch

    excluded_patterns = _excluded_patterns(config.get("not_in_nav"))

    def _is_excluded(document: str) -> bool:
        # fnmatchcase (not fnmatch): fnmatch normalises case on Windows
        # but not on Linux, so the same tree could be excluded on one
        # platform and flagged missing on the other.
        return any(
            fnmatch.fnmatchcase(document, pattern) for pattern in excluded_patterns
        )

    # The generator never lists README.md files (MkDocs serves them as their
    # directory's index), except the vendored-artefact provenance page;
    # mirror that here so generator and checker agree.
    required = {
        document
        for document in existing
        if Path(document).name != "README.md"
        or document == "references/vendor/README.md"
    }

    # Dead exclusion patterns are silent drift: an exclude_docs/not_in_nav
    # entry whose file was deleted (or never committed — e.g. an ADR added
    # to mkdocs.yml but not yet committed) matches nothing, and every
    # gate still passes while the intended exclusion quietly lapses.
    # Broad patterns are the opposite failure: ``*.md`` in not_in_nav
    # excludes every document and switches this checker off entirely
    # while still passing. A pattern may therefore match at most
    # MAX_EXCLUDED_PER_PATTERN files, and a *wildcard* pattern may not
    # match any domain checklist/profile document at all — excluding
    # one of those must be a deliberate, exact, reviewable path (the
    # legitimate exclusions are individual internal/overview/vendor
    # files), never a glob that silently grows with the tree.
    all_doc_files = {
        path.relative_to(docs_dir).as_posix()
        for path in docs_dir.rglob("*")
        if path.is_file()
    }

    def _is_domain_or_profile(document: str) -> bool:
        parts = document.split("/")
        return len(parts) > 1 and (
            parts[0] in SECURITY_DOMAINS or parts[0] == "profiles"
        ) and document.endswith(".md")

    for setting in ("not_in_nav", "exclude_docs"):
        for pattern in _excluded_patterns(config.get(setting)):
            matches = [
                candidate
                for candidate in all_doc_files
                if fnmatch.fnmatchcase(candidate, pattern)
            ]
            if not matches:
                problems.append(
                    f"mkdocs.yml {setting} pattern matches no document: {pattern}"
                )
                continue
            if len(matches) > MAX_EXCLUDED_PER_PATTERN:
                problems.append(
                    f"mkdocs.yml {setting} pattern '{pattern}' matches "
                    f"{len(matches)} documents (more than "
                    f"{MAX_EXCLUDED_PER_PATTERN}); broad exclusion "
                    "patterns disable navigation checking — list the "
                    "excluded files explicitly"
                )
            if any(char in pattern for char in "*?["):
                domain_matches = [
                    match for match in matches if _is_domain_or_profile(match)
                ]
                if domain_matches:
                    problems.append(
                        f"mkdocs.yml {setting} wildcard pattern '{pattern}' "
                        f"matches {len(domain_matches)} domain/profile "
                        f"document(s) (e.g. {sorted(domain_matches)[0]}); "
                        "exclude a checklist/profile only by its exact path"
                    )

    seen_declared: set[str] = set()
    for target in declared_targets:
        if target in seen_declared:
            problems.append(f"duplicate navigation entry: {target}")
        seen_declared.add(target)
    for target in sorted(set(declared_targets)):
        # Every local target must exist, not only .md ones: a nav entry
        # pointing at a missing asset/page is a broken site link.
        # Targets escaping docs/ (absolute or ../) are never valid.
        if (
            target.startswith(("/", "\\"))
            or ".." in Path(target).parts
            or not (docs_dir / target).is_file()
        ):
            problems.append(f"navigation entry does not exist: {target}")
    declared_set = set(declared_targets)
    for document in sorted(required):
        if document not in declared_set and not _is_excluded(document):
            problems.append(f"document is not in the navigation: {document}")

    # Order: the declared sequence must follow the generated sequence.
    # The comparison runs on the intersection of the two target sets,
    # so a missing or extra document (reported separately above) does
    # not also switch the order check off — previously any set
    # difference silently skipped it. The generated nav is parsed as
    # YAML (not regex-scraped) so quoted titles containing ": " cannot
    # corrupt the extraction and silently disable this check.
    try:
        generated_config = yaml.load(build_nav_yaml(root), Loader=_build_loader())
    except (yaml.YAMLError, UnicodeDecodeError) as error:
        return problems + [
            f"generated navigation is not valid YAML: {error}"
        ]
    if not isinstance(generated_config, list):
        return problems + ["generated navigation is not a YAML list"]
    generated_all, _generated_pairs = collect(generated_config, validate=False)
    generated = [
        target.split("#", 1)[0]
        for target in generated_all
        if not _is_external_target(target) and target.split("#", 1)[0]
    ]

    def _dedupe(sequence: list[str]) -> list[str]:
        seen: set[str] = set()
        result: list[str] = []
        for item in sequence:
            if item not in seen:
                seen.add(item)
                result.append(item)
        return result

    generated_unique = _dedupe(generated)
    declared_unique = _dedupe(declared_targets)
    common = set(generated_unique) & set(declared_unique)
    expected_order = [t for t in generated_unique if t in common]
    actual_order = [t for t in declared_unique if t in common]
    if expected_order != actual_order:
        for position, (expected, actual) in enumerate(
            zip(expected_order, actual_order)
        ):
            if expected != actual:
                problems.append(
                    f"navigation order diverges at entry {position + 1}: "
                    f"expected '{expected}' (generated order), found '{actual}'"
                )
                break

    # Titles: a leaf title must be the title the generator assigns — the
    # curated overview titles, ``Overview``/``Home`` for index pages, and
    # the document's own level-one heading everywhere else.
    for title, target in declared_pairs:
        clean_target = target.split("#", 1)[0]
        if "://" in target or not clean_target.endswith(".md"):
            continue
        document_path = docs_dir / clean_target
        if not document_path.is_file():
            continue
        if clean_target in OVERVIEW_TITLES:
            expected_title = OVERVIEW_TITLES[clean_target]
        elif Path(clean_target).name == "index.md":
            expected_title = "Home" if clean_target == "index.md" else "Overview"
        else:
            expected_title = _document_title(document_path)
        if title != expected_title:
            problems.append(
                f"navigation title for '{clean_target}' is '{title}', "
                f"expected '{expected_title}'"
            )

    # Nav-entry anchors: a fragment must resolve to a heading on the target
    # page as rendered by MkDocs (the site is the consumer of nav entries).
    from urllib.parse import unquote

    from .parser import parse_document

    parsed_docs: dict[str, object] = {}
    for _title, target in declared_pairs:
        if "#" not in target or "://" in target:
            continue
        clean_target, fragment = target.split("#", 1)
        if not clean_target.endswith(".md") or not fragment:
            continue
        document_path = docs_dir / clean_target
        if not document_path.is_file():
            continue
        if clean_target not in parsed_docs:
            try:
                text = document_path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeDecodeError):
                parsed_docs[clean_target] = None
            else:
                parsed_docs[clean_target] = parse_document(
                    document_path, clean_target, text
                )
        parsed = parsed_docs[clean_target]
        if parsed is None:
            continue
        decoded = unquote(fragment)
        if decoded not in parsed.mkdocs_anchors():
            problems.append(
                f"navigation anchor '{target}' does not match any heading "
                f"in '{clean_target}'"
            )
    return problems
