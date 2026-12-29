# SPDX-License-Identifier: Apache-2.0
"""Data model, regular expressions and constants shared by the validator.

Licensed under the Apache License, Version 2.0.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

# --------------------------------------------------------------------------- #
# Repository layout
# --------------------------------------------------------------------------- #

#: Repository root, derived from this file's location (``scripts/naabcheck``).
REPO_ROOT = Path(__file__).resolve().parents[2]

#: Directories that are scanned for documents.
DOC_ROOTS = ("docs",)

#: Root-level documents that are scanned alongside the ``docs`` tree.
ROOT_DOCUMENTS = (
    "README.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "CHANGELOG.md",
    "LICENSE",
    "NOTICE",
    "THIRD_PARTY_NOTICES.md",
    "AGENTS.md",
    "GITHUB-PUBLICATION.md",
    "LICENSES/README.md",
)

#: Root-level directories that are scanned alongside the ``docs`` tree.
#:
#: ``templates`` lives at the repository root rather than under ``docs/``
#: because MkDocs reserves the name ``docs/templates/`` for theme template
#: overrides, which would silently exclude the checklist templates from the
#: documentation site.
ROOT_DIRECTORIES = ("templates",)

#: Directory names that are never scanned, at any depth (build output and
#: tool caches). ``vendor`` is deliberately *not* in this set: only the one
#: vendored tree at ``docs/references/vendor/`` is excluded (see
#: :data:`EXCLUDED_VENDOR_PREFIX`); a ``vendor`` directory anywhere else
#: under ``docs/`` is ordinary published content and must be scanned,
#: otherwise dropping a page into ``docs/<domain>/vendor/`` would make it
#: invisible to every check while MkDocs still publishes it.
EXCLUDED_DIR_NAMES = frozenset(
    {
        ".git",
        ".github",
        ".venv",
        "venv",
        "node_modules",
        "site",
        "__pycache__",
        ".pytest_cache",
    }
)

#: The single vendored tree excluded from the document scan.
EXCLUDED_VENDOR_PREFIX = "docs/references/vendor/"

#: Files and directories that are excluded from the *document* scan entirely.
#:
#: ``tests`` is excluded because it contains deliberately broken fixtures.
#: ``LICENSES`` is excluded because it contains third-party licence texts.
EXCLUDED_PATH_PREFIXES = ("tests", "LICENSES")

#: The ASVS edition whose requirement list is vendored in
#: ``docs/references/vendor/``. Update together with the vendored file.
ASVS_VERSION = "5.0.0"

#: Path to the vendored ASVS requirement list.
ASVS_REQUIREMENTS_CSV = (
    Path("docs") / "references" / "vendor" / f"asvs-{ASVS_VERSION}-requirements.csv"
)

#: Path to the machine-readable source registry.
SOURCE_REGISTRY_CSV = Path("docs") / "references" / "source-registry.csv"

#: Path to the append-only control registry.
CONTROL_REGISTRY_CSV = Path("docs") / "references" / "control-registry.csv"

#: The 20 security domain directories, in canonical order.
SECURITY_DOMAINS = (
    "01-governance-risk",
    "02-network-security",
    "03-server-os-security",
    "04-web-application-security",
    "05-api-web-services-security",
    "06-database-security",
    "07-cloud-security",
    "08-container-orchestration-security",
    "09-devsecops-security",
    "10-identity-access-security",
    "11-data-privacy-security",
    "12-cryptography-secrets",
    "13-logging-monitoring",
    "14-backup-disaster-recovery",
    "15-incident-response",
    "16-email-dns-domain-security",
    "17-endpoint-security",
    "18-mobile-security",
    "19-physical-security",
    "20-ai-security",
)

#: Control identifier domain codes. Domain 03 is subdivided because Linux and
#: Windows hardening guidance is specific enough to warrant separate families.
DOMAIN_CODES = (
    "GRC",
    "NET",
    "SRV",
    "LNX",
    "WND",
    "WEB",
    "API",
    "DB",
    "CLD",
    "CTR",
    "DEV",
    "IAM",
    "DPB",
    "CRY",
    "LOG",
    "BDR",
    "IR",
    "EDM",
    "END",
    "MOB",
    "PHY",
    "AIS",
)

# --------------------------------------------------------------------------- #
# Regular expressions
# --------------------------------------------------------------------------- #

#: A control identifier: ``DOMAIN-TOPIC-NNN``.
#:
#: The topic code is two to fifteen uppercase letters or digits. It was originally
#: documented as two to five characters, widened to eight for Phase 1 identifiers
#: such as ``NET-REMOTE``, ``NET-WIRELESS``, ``NET-IDSIPS`` and ``NET-EXPOSE``,
#: and subsequently widened to fifteen characters so descriptive Domain 04–09
#: checklist identifiers (for example ``WEB-TENANTAUTHZ`` and ``DB-ENCTRANSIT``)
#: remain valid without breaking the append-only scheme.
# re.ASCII: ``\d`` must mean ASCII digits only — without the flag Python
# matches Unicode decimal digits (e.g. Arabic-Indic), letting IDs that
# violate the ASCII <NNN> scheme parse as controls.
CONTROL_ID_RE = re.compile(r"^[A-Z]{2,5}-[A-Z0-9]{2,15}-\d{3}$", re.ASCII)

#: A control identifier appearing anywhere in text. The numeric suffix is
#: matched permissively (``\d+``) so malformed long forms such as
#: ``WEB-SESS-0011`` are still recognised as identifier-shaped tokens and
#: reported as unknown references instead of escaping the scan.
CONTROL_ID_TOKEN_RE = re.compile(r"\b([A-Z]{2,5}-[A-Z0-9]{2,15}-\d+)\b", re.ASCII)

#: A checklist identifier: ``DOMAIN-TOPIC`` (no numeric suffix).
CHECKLIST_ID_RE = re.compile(r"^[A-Z]{2,5}-[A-Z0-9]{2,15}$", re.ASCII)

#: A heading that defines a control: ``DOMAIN-TOPIC-NNN Title``.
#:
#: This is matched against the heading *text* (the part after the ``###``
#: marker), not against the raw Markdown line.
CONTROL_HEADING_RE = re.compile(
    r"^(?P<id>[A-Z]{2,5}-[A-Z0-9]{2,15}-\d{3})[ \t]+(?P<title>.+?)[ \t]*$", re.ASCII
)

#: A control field bullet: ``- **Requirement:** value`` (also used for
#: checklist metadata bullets such as ``- **Checklist ID:** value``).
#: Leading indentation is spaces only: a tab-indented bullet renders as an
#: indented code block, not a list item, so it must not count as a field.
FIELD_BULLET_RE = re.compile(
    r"^[ ]*[-*][ \t]+\*\*(?P<name>[^*]+?):\*\*[ \t]*(?P<value>.*?)[ \t]*$"
)

#: An inline Markdown link: ``[text](target)``. Also matches images, angle-
#: bracket destinations (``[text](<a b.md>)``), one level of balanced
#: parentheses in the target, and titles in double quotes, single quotes or
#: parentheses.
INLINE_LINK_RE = re.compile(
    r"!?\[(?P<text>[^\]]*)\]\(\s*"
    r"(?P<target><[^>\n]*>|[^\s()]+(?:\([^\s()]*\)[^\s()]*)*)"
    r"(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^()]*\)))?\s*\)"
)

#: An HTML anchor link: ``<a href="target">`` (quoted or unquoted value).
#: The attribute scan is ``[^<>]*?`` rather than ``[^>]*?``: with the latter,
#: a line of repeated ``<a `` fragments (no closing ``>``) makes every start
#: position scan to end-of-line looking for ``href``, which is quadratic
#: (measured ~5s at 20KB, ~30s+ at 50KB). Forbidding ``<`` bounds each
#: attempt to its own tag fragment.
HTML_LINK_RE = re.compile(
    r"<a\s[^<>]*?\bhref\s*=\s*(?:\"(?P<dq>[^\"]*)\"|'(?P<sq>[^']*)'|(?P<uq>[^\s>]+))", re.I
)

#: A reference-style link definition: ``[label]: target`` with an optional
#: angle-bracket destination and an optional title in double quotes, single
#: quotes or parentheses.
REF_LINK_DEF_RE = re.compile(
    r"^\s{0,3}\[(?P<label>[^\]]+)\]:\s*"
    r"(?:<(?P<angle>[^>\n]*)>|(?P<target>\S+))"
    r"(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^()]*\)))?\s*$"
)

#: A full or collapsed reference-style link usage: ``[text][label]`` or
#: ``[label][]``. Shortcut references (``[label]`` alone) are deliberately not
#: matched: they are indistinguishable from bracketed prose. Label lengths
#: are capped: uncapped, a line of ``[`` characters is quadratic (measured
#: ~58s at 50KB) because every position rescans to end-of-line.
REF_LINK_USE_RE = re.compile(r"\[([^\]\n]{1,100})\]\[([^\]\n]{0,100})\]")

#: A bare URL in text. Commas are excluded because they are field separators in
#: the CSV registries and would otherwise be swallowed into the URL.
BARE_URL_RE = re.compile(r"(?<![\w])https?://[^\s<>)\]\"',;]+", re.IGNORECASE)

#: A bracketed template slot, e.g. ``[Checklist Title]``.
BRACKET_SLOT_RE = re.compile(r"\[(?P<slot>[^\]\n]{2,60})\]")

#: An ASVS citation. Recognised forms, all case-insensitive for the ``ASVS``
#: and version markers:
#:
#: * joined: ``ASVS v5.0.0-V6.2.1`` (the canonical OWASP form);
#: * comma- or space-separated: ``ASVS v5.0.0, V6.2.1`` / ``ASVS v4.0.0 V9.9.9``;
#: * bare: ``ASVS V6.2.1`` (no version named; the vendored version is implied);
#: * versioned without a preceding ``ASVS`` word: ``v5.0.0, V6.2.1``.
#:
#: Separators between ``ASVS``, the version and the requirement may be any
#: run of whitespace and ``-``, en/em dash, ``:``, ``;``, ``,``, ``/`` or
#: parentheses, so evasions such as ``ASVS-5.0.0-V98.98.98``,
#: ``ASVS (v5.0.0) V98.98.98`` and ``ASVS v5.0.0/V98.98.98`` are still
#: recognised as citations (and then fail requirement verification).
#: A four-part requirement (``V1.1.1.4``) is captured whole so it fails
#: verification instead of being truncated to the real ``V1.1.1``.
#: Zero-width characters are stripped by the caller before scanning.
ASVS_CITATION_RE = re.compile(
    # The ``ASVS`` word is case-insensitive. Two forms:
    #  * versioned: ``ASVS v5.0.0-V6.2.1`` — the requirement may use either
    #    case for its V (``v99.99.99`` is still a citation and must be
    #    reported);
    #  * bare: ``ASVS V6.2.1`` / ``ASVS v99.99.99`` — either case. A bare
    #    lowercase ``v<vendored-version>`` (``ASVS v5.0.0``) is a version
    #    mention rather than a requirement citation; the checker skips
    #    exactly that one form (see check_asvs_citations).
    # The requirement end forbids a following digit (not \b) so trailing
    # word characters (``V99.99.99blah``) still count as a citation attempt.
    r"(?i:\bASVS)[\s\-\u2013\u2014:;,/()]*"
    r"(?:(?P<vmark>[vV])?(?P<version>\d+\.\d+\.\d+(?:\.\d+)?)"
    r"[\s\-\u2013\u2014:;,/()]+(?P<req>[vV]\d+\.\d+\.\d+(?:\.\d+)?)(?!\d)"
    r"|(?P<req_bare>[vV]\d+\.\d+\.\d+(?:\.\d+)?)(?!\d))"
    # Versioned form without a preceding ``ASVS`` word. The version marker
    # is lowercase ``v`` only, so a comma-separated list of requirement
    # identifiers (``V1.2.1, V1.2.2``) is never read as version + requirement.
    r"|\bv(?P<version_bare>\d+\.\d+\.\d+(?:\.\d+)?)"
    r"[\s\-\u2013\u2014:;,/()]+(?P<req_bare2>[vV]\d+\.\d+\.\d+(?:\.\d+)?)(?!\d)"
)

#: A heading anchor as it appears in a link target (``#some-anchor``).
ANCHOR_RE = re.compile(r"^#(?P<anchor>.+)$")

#: A filename that violates the repository naming convention.
BAD_FILENAME_RE = re.compile(r"[^a-z0-9._-]")

# --------------------------------------------------------------------------- #
# Vocabulary
# --------------------------------------------------------------------------- #

#: The eleven fields every control must define, in canonical order.
REQUIRED_CONTROL_FIELDS = (
    "Requirement",
    "Security Objective",
    "Risk",
    "Applicability",
    "Priority",
    "Verification Type",
    "Verification Procedure",
    "Expected Result",
    "Evidence",
    "Remediation",
    "References",
)

#: Normalised lookup keys for :data:`REQUIRED_CONTROL_FIELDS`.
REQUIRED_CONTROL_FIELD_KEYS = tuple(
    f.replace(" ", "").lower() for f in REQUIRED_CONTROL_FIELDS
)

#: Optional extra control fields. Any other field bullet inside a control
#: is an error: an invented field (``**Status:**``, ``**Banana:**``) would
#: otherwise be silently ignored while looking authoritative to readers.
#: ``Remediation Note`` is the one optional field the corpus legitimately
#: uses (docs/20-ai-security/model-access-control.md).
OPTIONAL_CONTROL_FIELDS = ("Remediation Note",)

#: Normalised lookup keys for required plus optional control fields.
ALLOWED_CONTROL_FIELD_KEYS = REQUIRED_CONTROL_FIELD_KEYS + tuple(
    f.replace(" ", "").lower() for f in OPTIONAL_CONTROL_FIELDS
)

#: Allowed checklist review frequencies (``Monthly`` is used by the corpus;
#: ``On change`` is offered by the checklist template).
ALLOWED_REVIEW_FREQUENCIES = (
    "Monthly",
    "Quarterly",
    "Semiannual",
    "Annual",
    "On change",
)

#: Control domain codes permitted in each numbered domain directory.
#: Domain 03 is subdivided into SRV/LNX/WND (see :data:`DOMAIN_CODES`).
DOMAIN_DIRECTORY_CODES = {
    "01": ("GRC",),
    "02": ("NET",),
    "03": ("SRV", "LNX", "WND"),
    "04": ("WEB",),
    "05": ("API",),
    "06": ("DB",),
    "07": ("CLD",),
    "08": ("CTR",),
    "09": ("DEV",),
    "10": ("IAM",),
    "11": ("DPB",),
    "12": ("CRY",),
    "13": ("LOG",),
    "14": ("BDR",),
    "15": ("IR",),
    "16": ("EDM",),
    "17": ("END",),
    "18": ("MOB",),
    "19": ("PHY",),
    "20": ("AIS",),
}

#: Allowed control priorities.
ALLOWED_PRIORITIES = ("Required", "Recommended", "Advanced")

#: Allowed verification types.
ALLOWED_VERIFICATION_TYPES = ("Manual", "Automated", "Hybrid")

#: Allowed assessment statuses.
ALLOWED_ASSESSMENT_STATUSES = ("PASS", "FAIL", "PARTIAL", "NOT-TESTED", "N/A")

#: Allowed mapping relationship types.
ALLOWED_MAPPING_RELATIONSHIPS = ("Direct", "Partial", "Related")

#: Allowed source registry lifecycle states.
ALLOWED_SOURCE_STATUSES = (
    "stable",
    "draft",
    "archived",
    "deprecated",
    "obsolete",
    "under-review",
)

#: Allowed control registry lifecycle states.
#:
#: The registry's state is the *control's* state, and it is separate from the
#: state of the document that defines it:
#:
#: ``Reserved``
#:     The identifier has been allocated in advance. No control is written yet,
#:     and the identifier must not be reused for anything else.
#: ``Draft``
#:     The control is written and registered, but the checklist that defines it
#:     has not yet passed its independent technical review. A control is only
#:     promoted to ``Published`` when its checklist is released.
#: ``Published``
#:     The control has passed its independent technical review and is released
#:     with its checklist.
#: ``Retired``
#:     The control has been withdrawn. The identifier is permanently unavailable.
ALLOWED_CONTROL_STATUSES = ("Reserved", "Draft", "Published", "Retired")

#: Required section headings of a checklist document, in order.
#:
#: These are heading *texts*, without the leading ``##`` marker, because that
#: is what the parser records.
CHECKLIST_SECTIONS = (
    "Metadata",
    "1. Purpose",
    "2. Scope",
    "3. Applicability",
    "4. Prerequisites",
    "5. Security Checklist",
    "6. Assessment Summary",
    "7. References",
)

#: Required metadata keys of a checklist document.
CHECKLIST_METADATA_KEYS = (
    "Checklist ID",
    "Domain",
    "Version",
    "Status",
    "Review State",
    "Created",
    "Last Reviewed",
    "Review Frequency",
    "Applicable Environments",
    "Maintainer",
)

#: Allowed checklist document statuses.
#:
#: ``Status`` is the **release** state: whether the document is released.
ALLOWED_CHECKLIST_STATUSES = ("Draft", "Review", "Published", "Retired")

#: Allowed review states of a checklist document.
#:
#: ``Review State`` is the **milestone** the document has reached, and it is
#: deliberately a separate field from ``Status`` so that the two questions —
#: *has the content been written?* and *has it been independently reviewed and
#: released?* — are never conflated.
ALLOWED_CHECKLIST_REVIEW_STATES = (
    "Authoring In Progress",
    "Authoring Complete",
    "Technical Review",
    "Published",
)

#: The review state permitted for each release status.
#:
#: A document that is still being written, or whose authoring is complete but
#: which has not been submitted for review, is a ``Draft``: it is not released,
#: and its controls are ``Draft`` in the registry. A document under review is a
#: ``Review``. A released document is ``Published``, and only then are its
#: controls ``Published``.
CHECKLIST_STATUS_REVIEW_STATES = {
    "Draft": ("Authoring In Progress", "Authoring Complete"),
    "Review": ("Technical Review",),
    "Published": ("Published",),
    "Retired": ("Published",),
}

#: The control registry status implied by a checklist's review state.
REVIEW_STATE_CONTROL_STATUS = {
    "Authoring In Progress": "Draft",
    "Authoring Complete": "Draft",
    "Technical Review": "Draft",
    "Published": "Published",
}

#: Allowed development-status values used on domain index pages.
ALLOWED_DEVELOPMENT_STATUSES = (
    "Planned",
    "Researching",
    "In Progress",
    "Draft",
    "Review",
    "Published",
)

#: Statuses in which a checklist document counts as published content.
PUBLISHED_CHECKLIST_STATUSES = ("Published",)

#: Maximum line length enforced for Markdown prose (code lines are exempt).
MAX_LINE_LENGTH = 140

#: Placeholder markers that must not survive into published content. These are
#: generic editorial markers rather than template slots, which are detected
#: separately by :data:`BRACKET_SLOT_RE`.
PLACEHOLDER_TOKENS = (
    "TODO",
    "FIXME",
    "TBD",
    "lorem ipsum",
    "REPLACE_ME",
    "<insert ",
    "[insert ",
)

#: Bracketed tokens that are legitimate in published documentation and must not
#: be mistaken for an unresolved template slot.
ALLOWED_BRACKET_SLOTS = frozenset(
    {
        "PASS",
        "FAIL",
        "PARTIAL",
        "NOT-TESTED",
        "N/A",
        "Required",
        "Recommended",
        "Advanced",
        "Manual",
        "Automated",
        "Hybrid",
        "Published",
        "Draft",
        "Review",
        "Retired",
        "Planned",
        "Researching",
        "In Progress",
        "Authoring In Progress",
        "Authoring Complete",
        "Technical Review",
    }
)


# --------------------------------------------------------------------------- #
# Data classes
# --------------------------------------------------------------------------- #


@dataclass
class Field:
    """A ``- **Name:** value`` bullet and any continuation lines."""

    name: str
    value: str
    line: int
    continuation_lines: list[str] = field(default_factory=list)

    @property
    def key(self) -> str:
        """Normalised lookup key for the field name."""
        return self.name.replace(" ", "").lower()

    @property
    def is_empty(self) -> bool:
        """True when the field has no substantive text.

        Fence delimiter lines are not substance: a field whose only
        continuation is an empty fenced block (`` ``` `` / `` ``` ``)
        renders as an empty code block and counts as empty.
        """
        if self.value.strip():
            return False
        for line in self.continuation_lines:
            stripped = line.strip()
            if not stripped:
                continue
            if re.fullmatch(r"(?:`{3,}|~{3,})[^`~]*", stripped):
                continue
            return False
        return True


@dataclass
class Control:
    """A single security control defined by a level-three heading."""

    control_id: str
    title: str
    line: int
    file: Path
    fields: list[Field] = field(default_factory=list)

    def field(self, name: str) -> Field | None:
        """Return the first field with the given name (case/space-insensitive)."""
        key = name.replace(" ", "").lower()
        for item in self.fields:
            if item.key == key:
                return item
        return None

    def field_map(self) -> dict[str, Field]:
        """Return the control's fields keyed by normalised name."""
        return {item.key: item for item in self.fields}


@dataclass
class Document:
    """A parsed Markdown document."""

    path: Path
    rel_path: str
    lines: list[str]
    headings: list[tuple[int, str, int]] = field(default_factory=list)
    controls: list[Control] = field(default_factory=list)
    metadata: dict[str, Field] = field(default_factory=dict)
    #: Metadata bullet names declared more than once (the first wins).
    metadata_duplicates: list[str] = field(default_factory=list)
    links: list[tuple[str, int]] = field(default_factory=list)
    bare_urls: list[tuple[str, int]] = field(default_factory=list)
    reference_links: dict[str, str] = field(default_factory=dict)
    #: ``(normalised label, line)`` for every full/collapsed reference usage.
    reference_usages: list[tuple[str, int]] = field(default_factory=list)
    #: True when a fenced code block is never closed; everything after the
    #: opening fence is code, which almost always indicates a lost fence.
    unterminated_fence: bool = False
    is_checklist: bool = False
    #: Caches populated lazily by the checks (prose lines with code blanked,
    #: fenced-code mask, heading anchors). Lines/headings never change
    #: after parsing, so caching is safe within a validation run.
    prose_cache: list[str] | None = field(default=None, repr=False)
    mask_cache: list[bool] | None = field(default=None, repr=False)
    anchors_cache: set[str] | None = field(default=None, repr=False)
    mkdocs_anchors_cache: set[str] | None = field(default=None, repr=False)

    @property
    def heading_texts(self) -> list[str]:
        """Level-two and level-three heading texts, in document order."""
        return [text for level, text, _ in self.headings if level in (2, 3)]

    def heading_level(self, text: str) -> int | None:
        """Return the level of the first heading matching ``text`` exactly."""
        for level, heading, _ in self.headings:
            if heading == text:
                return level
        return None

    def anchors(self) -> set[str]:
        """Return the GitHub-style heading anchors present in this document."""
        if self.anchors_cache is not None:
            return set(self.anchors_cache)
        from .anchors import github_anchor

        seen: set[str] = set()
        self.anchors_cache = {
            github_anchor(text, seen)
            for _level, text, _line in sorted(
                self.headings,
                key=lambda item: item[2],
            )
        }
        # Return a copy so a caller mutating the result cannot pollute
        # the cached set for later calls.
        return set(self.anchors_cache)

    def mkdocs_anchors(self) -> set[str]:
        """Return the MkDocs-rendered heading anchors in this document."""
        if self.mkdocs_anchors_cache is not None:
            return set(self.mkdocs_anchors_cache)
        from .anchors import mkdocs_anchor

        seen: set[str] = set()
        self.mkdocs_anchors_cache = {
            mkdocs_anchor(text, seen)
            for _level, text, _line in sorted(
                self.headings,
                key=lambda item: item[2],
            )
        }
        return set(self.mkdocs_anchors_cache)


@dataclass
class Finding:
    """A single validation problem."""

    severity: str  # "error" | "warning"
    code: str
    message: str
    file: str
    line: int | None = None
    hint: str | None = None

    def format(self) -> str:
        """Return a single-line human-readable representation."""
        location = self.file
        if self.line:
            location = f"{self.file}:{self.line}"
        text = f"{location}: [{self.severity}] {self.code}: {self.message}"
        if self.hint:
            text = f"{text}\n    hint: {self.hint}"
        return text


@dataclass
class Report:
    """Collected findings and the summary counters."""

    findings: list[Finding] = field(default_factory=list)
    stats: dict[str, int] = field(default_factory=dict)

    def add(
        self,
        severity: str,
        code: str,
        message: str,
        file: str,
        line: int | None = None,
        hint: str | None = None,
    ) -> None:
        """Record a finding."""
        self.findings.append(Finding(severity, code, message, file, line, hint))

    def error(
        self, code: str, message: str, file: str, line: int | None = None, hint: str | None = None
    ) -> None:
        """Record an error-severity finding."""
        self.add("error", code, message, file, line, hint)

    def warning(
        self, code: str, message: str, file: str, line: int | None = None, hint: str | None = None
    ) -> None:
        """Record a warning-severity finding."""
        self.add("warning", code, message, file, line, hint)

    @property
    def errors(self) -> list[Finding]:
        """All error-severity findings."""
        return [f for f in self.findings if f.severity == "error"]

    @property
    def warnings(self) -> list[Finding]:
        """All warning-severity findings."""
        return [f for f in self.findings if f.severity == "warning"]

    @property
    def ok(self) -> bool:
        """True when no error-severity finding was recorded."""
        return not self.errors
