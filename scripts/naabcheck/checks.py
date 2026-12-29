# SPDX-License-Identifier: Apache-2.0
"""The individual validation checks performed by the NaaB validator.

Licensed under the Apache License, Version 2.0.

Each check is a function that takes the parsed documents and registries and
records findings on a :class:`~naabcheck.model.Report`. Severity semantics:

* **error** — the repository is invalid; the validator exits non-zero.
* **warning** — a quality or hygiene issue; reported but does not fail the run
  unless ``--strict`` is supplied.
"""

from __future__ import annotations

import os
import re
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote, urlparse

from .model import (
    ALLOWED_ASSESSMENT_STATUSES,
    ALLOWED_CONTROL_FIELD_KEYS,
    ALLOWED_REVIEW_FREQUENCIES,
    ALLOWED_BRACKET_SLOTS,
    ALLOWED_CHECKLIST_REVIEW_STATES,
    ALLOWED_CHECKLIST_STATUSES,
    ALLOWED_CONTROL_STATUSES,
    ALLOWED_DEVELOPMENT_STATUSES,
    ALLOWED_MAPPING_RELATIONSHIPS,
    ALLOWED_PRIORITIES,
    ALLOWED_SOURCE_STATUSES,
    ALLOWED_VERIFICATION_TYPES,
    ANCHOR_RE,
    ASVS_CITATION_RE,
    ASVS_VERSION,
    BAD_FILENAME_RE,
    BRACKET_SLOT_RE,
    CHECKLIST_METADATA_KEYS,
    CHECKLIST_SECTIONS,
    CHECKLIST_STATUS_REVIEW_STATES,
    CONTROL_ID_RE,
    CONTROL_ID_TOKEN_RE,
    DOMAIN_CODES,
    DOMAIN_DIRECTORY_CODES,
    EXCLUDED_DIR_NAMES,
    INLINE_LINK_RE,
    MAX_LINE_LENGTH,
    PLACEHOLDER_TOKENS,
    REF_LINK_DEF_RE,
    REQUIRED_CONTROL_FIELD_KEYS,
    REQUIRED_CONTROL_FIELDS,
    REVIEW_STATE_CONTROL_STATUS,
    ROOT_DOCUMENTS,
    SECURITY_DOMAINS,
    Control,
    Document,
    Report,
)
from .parser import (
    blank_html_comments_lines,
    blank_inline_code,
    inline_code_spans,
    match_fence_open,
)
from .registry import (
    ControlRecord,
    SourceRecord,
    normalize_url,
    read_csv_rows,
    registered_urls,
    successor_cycle_ids,
)

# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #


def _rel(root: Path, path: Path) -> str:
    """Return a POSIX-style path relative to the repository root."""
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def _rel_any(root: Path, path: Path) -> str:
    """Return ``path`` relative to ``root`` under either root spelling.

    ``path`` is usually fully resolved while a caller's ``root`` may not
    be (symlinked or short-name roots, e.g. macOS ``/var`` → ``/private/var``);
    fall back to the resolved root before giving up and returning the
    absolute path (which would never match a repository-relative key).
    """
    relative = _rel(root, path)
    if relative == path.as_posix():
        try:
            relative = _rel(root.resolve(), path)
        except (OSError, RuntimeError):
            # Resolution can fail on restricted or vanished paths; keep the
            # original POSIX path returned by ``_rel(root, path)``.
            pass
    return relative


def _strip_code_segments(lines: list[str]) -> list[bool]:
    """Return a mask marking which lines are inside fenced code blocks."""
    from .parser import _is_fence_end

    mask: list[bool] = []
    fence: str | None = None
    for line in lines:
        if fence is None:
            opened = match_fence_open(line)
            if opened is not None:
                fence = opened
                mask.append(True)
                continue
            mask.append(False)
        else:
            inside = not _is_fence_end(line, fence)
            if not inside:
                fence = None
            mask.append(True)
    return mask


#: Assessment-summary metric line, e.g.
#: ``| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |``.
_ASSESSMENT_METRIC_RE = re.compile(
    r"^\|\s*(?P<priority>Required|Recommended|Advanced)\s+—\s+"
    r"PASS\s*/\s*FAIL\s*/\s*PARTIAL\s*/\s*NOT-TESTED\s*/\s*N/A\s*\|\s*"
    r"(?P<counts>\d+(?:\s*/\s*\d+){4})\s*\|"
)

#: Assessment-summary total line, e.g. ``| Total controls | 9 |``.
_ASSESSMENT_TOTAL_RE = re.compile(r"^\|\s*Total controls\s*\|\s*(?P<count>\d+)\s*\|")


def _markdown_text_only(lines: list[str], mask: list[bool] | None = None) -> list[str]:
    """Return the document with code content blanked out.

    Fenced blocks are blanked entirely and inline code spans are blanked
    in the remaining lines, so control references, ASVS citations and
    URLs that appear only as code examples are not mistaken for prose
    references or citations.
    """
    if mask is None:
        mask = _strip_code_segments(lines)
    # Fence delimiter lines are blanked too: their info strings are code
    # as well, and must not leak URLs or citation-shaped text into the
    # prose scans. Line positions are preserved (empty lines). Inline
    # code spans may wrap across lines, so blanking is stateful; a fence
    # boundary resets any span opened before it.
    from .parser import _blank_line_stateful

    result: list[str] = []
    open_run = 0
    for index, line in enumerate(lines):
        if mask[index]:
            result.append("")
            open_run = 0
            continue
        blanked, open_run = _blank_line_stateful(line, open_run)
        result.append(blanked)
    # HTML comments are invisible when rendered: blank them as well so
    # commented-out citations/references are not scanned as prose.
    return blank_html_comments_lines(result)


def _code_mask(doc: Document) -> list[bool]:
    """Return the cached fenced-code mask for ``doc``."""
    if doc.mask_cache is None:
        doc.mask_cache = _strip_code_segments(doc.lines)
    return doc.mask_cache


def _prose_lines(doc: Document) -> list[str]:
    """Return the cached code-blanked prose lines for ``doc``."""
    if doc.prose_cache is None:
        doc.prose_cache = _markdown_text_only(doc.lines, _code_mask(doc))
    return doc.prose_cache


#: Zero-width and bidi/format characters that render invisibly. Left in
#: place they split identifier/citation tokens (``WEB-AUTH-\u200b999``,
#: ``ASVS v5.0.0\u200b-V98.98.98``) so token scans miss them while
#: readers still see the citation.
_ZERO_WIDTH_RE = re.compile("[\u200b-\u200f\u202a-\u202e\u2060\ufeff]")


def _strip_zero_width(text: str) -> str:
    """Remove invisible format characters before token scanning."""
    return _ZERO_WIDTH_RE.sub("", text)


def _defined_control_ids(documents: dict[str, Document]) -> set[str]:
    """Return identifiers of controls actually defined in documents."""
    return {
        control.control_id
        for doc in documents.values()
        for control in doc.controls
    }


# --------------------------------------------------------------------------- #
# Check: repository structure
# --------------------------------------------------------------------------- #


def check_repository_structure(root: Path, report: Report) -> None:
    """Verify that every expected directory and key file exists."""
    expected_dirs = [
        "docs",
        "docs/profiles",
        "docs/mappings",
        "docs/references",
        "docs/references/vendor",
        "docs/assets",
        "templates",
        "scripts",
        "tests",
        "LICENSES",
        ".github/ISSUE_TEMPLATE",
        ".github/workflows",
    ]
    expected_dirs += [f"docs/{domain}" for domain in SECURITY_DOMAINS]

    expected_files = [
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
        "mkdocs.yml",
        "requirements-dev.txt",
        "LICENSES/CC-BY-SA-4.0.txt",
        "LICENSES/Apache-2.0.txt",
        "docs/references/source-registry.csv",
        "docs/references/control-registry.csv",
        "docs/references/vendor/asvs-5.0.0-requirements.csv",
        "templates/checklist-template.md",
        "templates/control-template.md",
        "templates/assessment-report-template.md",
        "templates/risk-acceptance-template.md",
        "templates/mapping-template.csv",
        "docs/profiles/index.md",
        "docs/mappings/index.md",
        "docs/references/index.md",
        "docs/00-overview/index.md",
        "scripts/validate-checklists.py",
        ".github/PULL_REQUEST_TEMPLATE.md",
        ".editorconfig",
        ".gitattributes",
        ".gitignore",
        "assets/brand/naab-security-checklist-logo-light.svg",
        "assets/brand/naab-security-checklist-logo-dark.svg",
    ]

    for relative in expected_dirs:
        if not (root / relative).is_dir():
            report.error(
                "REPO-MISSING-DIR",
                f"expected directory is missing: {relative}",
                relative,
            )

    for relative in expected_files:
        if not (root / relative).is_file():
            report.error(
                "REPO-MISSING-FILE",
                f"expected file is missing: {relative}",
                relative,
            )


def check_org_consistency(root: Path, report: Report) -> None:
    """NaaBTech org consistency (2026-12-28): README brand header/footer
    and a .gitignore that does not ignore tracked artifacts."""
    readme_path = root / "README.md"
    if readme_path.is_file():
        readme = readme_path.read_text(encoding="utf-8", errors="replace")
        for needle in (
            'srcset="assets/brand/naab-security-checklist-logo-dark.svg"',
            'src="assets/brand/naab-security-checklist-logo-light.svg" '
            'alt="NaaB Security Checklist" width="520"',
            "Part of [NaaB Tech](https://github.com/NaaBTech)",
        ):
            if needle not in readme:
                report.error(
                    "ORG-CONSISTENCY-README",
                    f"README.md org-consistency element missing: {needle!r}",
                    "README.md",
                )
    gitignore_path = root / ".gitignore"
    if gitignore_path.is_file():
        lines = {
            ln.strip()
            for ln in gitignore_path.read_text(
                encoding="utf-8", errors="replace").splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        }
        for banned in ("dist/", "dist", "*.zip"):
            if banned in lines:
                report.error(
                    "ORG-CONSISTENCY-GITIGNORE",
                    f".gitignore ignores tracked artifacts via {banned!r} "
                    "(dist/catalog/ is tracked; only *manual-apply*.zip "
                    "may be ignored)",
                    ".gitignore",
                )


# --------------------------------------------------------------------------- #
# Check: domain index pages
# --------------------------------------------------------------------------- #


def check_domain_indexes(root: Path, documents: dict[str, Document], report: Report) -> None:
    """Verify that each security domain has a substantive index page."""
    for domain in SECURITY_DOMAINS:
        directory = root / "docs" / domain
        index = directory / "index.md"
        relative = f"docs/{domain}/index.md"

        if not index.is_file():
            report.error(
                "DOMAIN-MISSING-INDEX",
                f"security domain has no index.md: docs/{domain}",
                relative,
            )
            continue

        doc = documents.get(relative)
        if doc is None:
            report.error(
                "DOMAIN-INDEX-UNREADABLE",
                f"domain index exists on disk but was not parsed: {relative}",
                relative,
                hint="the document loader skipped it (unreadable or undecodable); "
                "see DOCUMENT-UNREADABLE findings",
            )
            continue

        # Headings and the status declaration are read from the parsed
        # structure and code-masked text, so a required section that exists
        # only inside a fenced code block does not satisfy the check.
        text = "\n".join(_prose_lines(doc))
        if len(text.strip()) < 400:
            report.error(
                "DOMAIN-THIN-INDEX",
                "domain index is too short to be useful; it must describe scope, "
                "planned checklist topics, relevant standards and development status",
                relative,
                hint="see docs/00-overview/ for the expected structure of a domain index",
            )

        level_two = {heading for level, heading, _line in doc.headings if level == 2}
        for heading in ("Scope", "Planned Checklists", "Relevant Standards"):
            if heading not in level_two:
                report.error(
                    "DOMAIN-INDEX-SECTION",
                    f"domain index is missing the required section '## {heading}'",
                    relative,
                )

        if "**Status:**" not in text:
            report.error(
                "DOMAIN-INDEX-STATUS",
                "domain index does not declare a development status",
                relative,
                hint=(
                    "allowed values: "
                    + ", ".join(ALLOWED_DEVELOPMENT_STATUSES)
                ),
            )
        else:
            for match in re.finditer(r"\*\*Status:\*\*\s*(.+)", text):
                value = match.group(1).strip().strip("*").strip()
                if value and value not in ALLOWED_DEVELOPMENT_STATUSES:
                    report.error(
                        "DOMAIN-INDEX-STATUS-VALUE",
                        f"invalid development status '{value}'",
                        relative,
                        hint=(
                            "allowed values: "
                            + ", ".join(ALLOWED_DEVELOPMENT_STATUSES)
                        ),
                    )


# --------------------------------------------------------------------------- #
# Check: checklist structure and control fields
# --------------------------------------------------------------------------- #


def check_checklist_structure(root: Path, documents: dict[str, Document], report: Report) -> None:
    """Verify section structure, metadata and the eleven required control fields.

    Every document defining controls must declare valid checklist metadata
    (``## Metadata`` with a valid ``Checklist ID``) and satisfy the eight-section
    checklist layout. The control-field rules apply to every control as well.
    """
    # A Checklist ID is the identifier of a document: two documents
    # declaring the same one make every checklist-scoped lookup ambiguous.
    seen_checklist_ids: dict[str, str] = {}
    for relative, doc in sorted(documents.items()):
        checklist_field = doc.metadata.get("Checklist ID")
        if not checklist_field:
            continue
        checklist_id = checklist_field.value.strip()
        if checklist_id in seen_checklist_ids:
            report.error(
                "DUPLICATE-CHECKLIST-ID",
                f"checklist ID '{checklist_id}' is declared by both "
                f"'{seen_checklist_ids[checklist_id]}' and '{relative}'",
                relative,
                checklist_field.line,
                hint="a Checklist ID identifies exactly one document; "
                "give the second document its own identifier",
            )
        else:
            seen_checklist_ids[checklist_id] = relative

    for relative, doc in sorted(documents.items()):
        if doc.is_checklist:
            _check_checklist_sections(doc, report)
            _check_control_headings(doc, report)
        elif doc.controls:
            report.error(
                "CHECKLIST-INVALID-FORMAT",
                "document defines controls without valid '## Metadata' and 'Checklist ID'",
                relative,
                doc.controls[0].line,
                hint=(
                    "declare '## Metadata' with '- **Checklist ID:**' and the "
                    "required checklist sections"
                ),
            )

        for control in doc.controls:
            _check_control_fields(doc, control, report)


def _check_checklist_sections(doc: Document, report: Report) -> None:
    """Verify the section structure and metadata of a checklist document."""
    relative = doc.rel_path

    heading_levels = {text: level for level, text, _ in doc.headings}
    for section in CHECKLIST_SECTIONS:
        if section not in heading_levels:
            report.error(
                "CHECKLIST-MISSING-SECTION",
                f"checklist is missing the required section '{section}'",
                relative,
            )
        elif heading_levels[section] != 2:
            report.error(
                "CHECKLIST-SECTION-LEVEL",
                f"section '{section}' must be a level-two heading",
                relative,
            )

    # The eight sections must also appear once each, in canonical order. A
    # presence-only check cannot see a duplicated or transposed section.
    seen_sections: set[str] = set()
    positions: dict[str, int] = {}
    for position, (level, text, line) in enumerate(doc.headings):
        if level != 2 or text not in CHECKLIST_SECTIONS:
            continue
        if text in seen_sections:
            report.error(
                "CHECKLIST-DUPLICATE-SECTION",
                f"checklist section '{text}' appears more than once",
                relative,
                line,
            )
            continue
        seen_sections.add(text)
        positions[text] = position
    ordered = [section for section in CHECKLIST_SECTIONS if section in positions]
    for earlier, later in zip(ordered, ordered[1:]):
        if positions[earlier] > positions[later]:
            report.error(
                "CHECKLIST-SECTION-ORDER",
                f"checklist sections are out of order: '{later}' must come "
                f"after '{earlier}'",
                relative,
                hint="sections must follow the canonical order: "
                + ", ".join(CHECKLIST_SECTIONS),
            )
            break

    checklist_id_field = doc.metadata.get("Checklist ID")
    if checklist_id_field:
        checklist_id = checklist_id_field.value.strip()
        domain_code = checklist_id.split("-", 1)[0]
        if domain_code not in DOMAIN_CODES:
            report.error(
                "CHECKLIST-ID-UNKNOWN-DOMAIN",
                f"checklist identifier '{checklist_id}' uses an unknown "
                f"domain code '{domain_code}'",
                relative,
                checklist_id_field.line,
                hint="known domain codes: " + ", ".join(DOMAIN_CODES),
            )
        for control in doc.controls:
            if not control.control_id.startswith(checklist_id + "-"):
                report.error(
                    "CONTROL-CHECKLIST-MISMATCH",
                    f"control '{control.control_id}' does not belong to "
                    f"checklist '{checklist_id}'",
                    relative,
                    control.line,
                    hint="a control identifier must start with its checklist "
                    "identifier followed by '-'",
                )

    for duplicate_name in doc.metadata_duplicates:
        report.error(
            "CHECKLIST-DUPLICATE-METADATA",
            f"checklist metadata declares '{duplicate_name}' more than once; "
            "the first declaration wins and later ones are ignored",
            relative,
            doc.metadata[duplicate_name].line
            if duplicate_name in doc.metadata
            else None,
        )

    present = list(doc.metadata.keys())
    for key in CHECKLIST_METADATA_KEYS:
        if key not in present:
            report.error(
                "CHECKLIST-MISSING-METADATA",
                f"checklist metadata is missing '{key}'",
                relative,
            )
        else:
            field = doc.metadata[key]
            if not field.value.strip():
                report.error(
                    "CHECKLIST-EMPTY-METADATA",
                    f"checklist metadata '{key}' has no value",
                    relative,
                    field.line,
                )

    for date_key in ("Created", "Last Reviewed"):
        date_field = doc.metadata.get(date_key)
        if date_field and date_field.value.strip():
            raw_date = date_field.value.strip()
            if not _is_iso_date(raw_date):
                report.error(
                    "CHECKLIST-DATE-FORMAT",
                    f"checklist metadata '{date_key}' is '{raw_date}', "
                    "expected a YYYY-MM-DD date",
                    relative,
                    date_field.line,
                )
            elif _is_future_iso_date(raw_date):
                report.error(
                    "CHECKLIST-DATE-FUTURE",
                    f"checklist metadata '{date_key}' is '{raw_date}', "
                    "which is in the future",
                    relative,
                    date_field.line,
                )

    created_field = doc.metadata.get("Created")
    reviewed_field = doc.metadata.get("Last Reviewed")
    if (
        created_field
        and reviewed_field
        and _is_iso_date(created_field.value.strip())
        and _is_iso_date(reviewed_field.value.strip())
        and reviewed_field.value.strip() < created_field.value.strip()
    ):
        report.error(
            "CHECKLIST-DATE-ORDER",
            f"checklist metadata 'Last Reviewed' "
            f"({reviewed_field.value.strip()}) precedes 'Created' "
            f"({created_field.value.strip()})",
            relative,
            reviewed_field.line,
        )

    version_field = doc.metadata.get("Version")
    if version_field and version_field.value.strip():
        version_value = version_field.value.strip()
        if not re.fullmatch(
            r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?",
            version_value,
        ):
            report.error(
                "CHECKLIST-VERSION-FORMAT",
                f"checklist metadata 'Version' is '{version_value}', "
                "expected a semantic version such as 1.0.0",
                relative,
                version_field.line,
            )

    frequency_field = doc.metadata.get("Review Frequency")
    if frequency_field and frequency_field.value.strip():
        frequency_value = frequency_field.value.strip()
        if frequency_value not in ALLOWED_REVIEW_FREQUENCIES:
            report.error(
                "CHECKLIST-REVIEW-FREQUENCY-VALUE",
                f"invalid review frequency '{frequency_value}'",
                relative,
                frequency_field.line,
                hint="allowed values: " + ", ".join(ALLOWED_REVIEW_FREQUENCIES),
            )

    # Domain metadata and the checklist-ID domain code must agree with
    # the numbered domain directory the document lives in; a checklist
    # filed under the wrong domain (or mislabelled) misleads readers
    # and breaks domain-scoped reporting.
    directory_match = re.match(r"docs/(\d{2})-[^/]+/", relative)
    if directory_match and checklist_id_field:
        number = directory_match.group(1)
        allowed_codes = DOMAIN_DIRECTORY_CODES.get(number, ())
        checklist_code = checklist_id_field.value.strip().split("-", 1)[0]
        if allowed_codes and checklist_code not in allowed_codes:
            report.error(
                "CHECKLIST-DOMAIN-MISMATCH",
                f"checklist '{checklist_id_field.value.strip()}' uses domain "
                f"code '{checklist_code}' but lives in domain {number} "
                f"(expected {' or '.join(allowed_codes)})",
                relative,
                checklist_id_field.line,
            )
        domain_field = doc.metadata.get("Domain")
        if domain_field and domain_field.value.strip():
            domain_value = domain_field.value.strip()
            if not domain_value.startswith(number + " "):
                report.error(
                    "CHECKLIST-DOMAIN-MISMATCH",
                    f"checklist metadata 'Domain' is '{domain_value}' but "
                    f"the document lives in domain {number}",
                    relative,
                    domain_field.line,
                    hint=f"Domain must start with '{number} \u00b7 '",
                )

    # The Purpose section must say something; an empty one is a stub
    # that presence-only section checks cannot see.
    for position, (level, text, line) in enumerate(doc.headings):
        if level == 2 and text == "1. Purpose":
            end_line = next(
                (
                    later_line - 1
                    for later_level, _later_text, later_line in doc.headings[
                        position + 1 :
                    ]
                    if later_level == 2
                ),
                len(doc.lines),
            )
            body = [
                prose_line
                for prose_line in _prose_lines(doc)[line:end_line]
                if prose_line.strip()
            ]
            if not body:
                report.error(
                    "CHECKLIST-EMPTY-PURPOSE",
                    "checklist '1. Purpose' section is empty",
                    relative,
                    line,
                )
            break

    # Controls belong in section 5. A control defined in the Purpose or
    # References section is still parsed and registered, but readers
    # (and the assessment summary) expect it in the checklist proper.
    section_five = next(
        (
            line
            for level, text, line in doc.headings
            if level == 2 and text == "5. Security Checklist"
        ),
        None,
    )
    section_six = next(
        (
            line
            for level, text, line in doc.headings
            if level == 2 and text == "6. Assessment Summary"
        ),
        None,
    )
    if section_five is not None:
        for control in doc.controls:
            if control.line < section_five or (
                section_six is not None and control.line > section_six
            ):
                report.error(
                    "CONTROL-OUTSIDE-CHECKLIST-SECTION",
                    f"control '{control.control_id}' is defined outside "
                    "the '5. Security Checklist' section",
                    relative,
                    control.line,
                    hint="move the control heading and its fields into "
                    "section 5, before '6. Assessment Summary'",
                )

    status = doc.metadata.get("Status")
    if status:
        value = status.value.strip()
        if value not in ALLOWED_CHECKLIST_STATUSES:
            report.error(
                "CHECKLIST-STATUS-VALUE",
                f"invalid checklist status '{value}'",
                relative,
                status.line,
                hint="allowed values: " + ", ".join(ALLOWED_CHECKLIST_STATUSES),
            )

    review_state = doc.metadata.get("Review State")
    if review_state:
        value = review_state.value.strip()
        if value not in ALLOWED_CHECKLIST_REVIEW_STATES:
            report.error(
                "CHECKLIST-REVIEW-STATE-VALUE",
                f"invalid checklist review state '{value}'",
                relative,
                review_state.line,
                hint="allowed values: "
                + ", ".join(ALLOWED_CHECKLIST_REVIEW_STATES),
            )
        elif status:
            release_state = status.value.strip()
            permitted = CHECKLIST_STATUS_REVIEW_STATES.get(release_state, ())
            if value not in permitted:
                report.error(
                    "CHECKLIST-STATUS-REVIEW-STATE",
                    f"checklist status '{release_state}' is not consistent with "
                    f"review state '{value}'",
                    relative,
                    review_state.line,
                    hint="status '" + release_state + "' permits: "
                    + ", ".join(permitted),
                )

    summary_heading = next(
        (
            index
            for index, (level, text, _line) in enumerate(doc.headings)
            if level == 2 and text == "6. Assessment Summary"
        ),
        None,
    )
    if summary_heading is not None and doc.controls:
        start_line = doc.headings[summary_heading][2]
        end_line = next(
            (
                line - 1
                for level, _text, line in doc.headings[summary_heading + 1 :]
                if level == 2
            ),
            len(doc.lines),
        )
        # Fenced code inside the summary section is sample content, not
        # the assessment table: a summary that exists only inside a
        # fence must not satisfy (or contradict) these checks.
        code_mask = _code_mask(doc)
        summary_lines = [
            "" if code_mask[start_line + offset] else block_line
            for offset, block_line in enumerate(doc.lines[start_line:end_line])
        ]
        controls_by_id = {control.control_id: control for control in doc.controls}
        # Presence is judged by actual table rows parsed below, not by a
        # substring search over the block (which an HTML table or a prose
        # mention would satisfy without any countable row).
        summary_row_ids: set[str] = set()

        # Derived counts from the assessment table itself: the metric lines
        # beneath the table must agree with these, per priority.
        derived_counts: dict[str, dict[str, int]] = {
            priority: {status: 0 for status in ALLOWED_ASSESSMENT_STATUSES}
            for priority in ALLOWED_PRIORITIES
        }
        metric_lines: dict[str, tuple[list[int], int]] = {}

        for offset, line in enumerate(summary_lines):
            stripped = line.strip()
            if not stripped.startswith("|"):
                continue
            raw_cells = re.split(r"(?<!\\)\|", stripped.strip("|"))
            cells = [cell.replace(r"\|", "|").strip() for cell in raw_cells]
            if not cells:
                continue
            line_no = start_line + offset + 1

            metric_match = _ASSESSMENT_METRIC_RE.match(line)
            if metric_match:
                priority = metric_match.group("priority")
                if priority in metric_lines:
                    report.error(
                        "ASSESSMENT-COUNT-DUPLICATE",
                        f"assessment summary repeats the metric line for "
                        f"'{priority}'; only the first occurrence is checked",
                        relative,
                        line_no,
                    )
                    continue
                metric_lines[priority] = (
                    [int(part) for part in metric_match.group("counts").split("/")],
                    line_no,
                )
                continue
            total_match = _ASSESSMENT_TOTAL_RE.match(line)
            if total_match:
                declared_total = int(total_match.group("count"))
                if declared_total != len(doc.controls):
                    report.error(
                        "ASSESSMENT-COUNT-MISMATCH",
                        f"assessment summary declares {declared_total} total "
                        f"controls but the checklist defines {len(doc.controls)}",
                        relative,
                        line_no,
                    )
                continue

            first_cell = cells[0].strip("`").strip()
            if not CONTROL_ID_RE.fullmatch(first_cell):
                continue
            control = controls_by_id.get(first_cell)
            if control is None:
                report.error(
                    "CHECKLIST-SUMMARY-UNKNOWN-CONTROL",
                    f"checklist assessment summary references undefined control '{first_cell}'",
                    relative,
                    line_no,
                )
                continue
            if first_cell in summary_row_ids:
                report.error(
                    "CHECKLIST-SUMMARY-DUPLICATE-ROW",
                    f"assessment summary row for '{first_cell}' appears more "
                    "than once; duplicate rows are not counted",
                    relative,
                    line_no,
                )
                continue
            summary_row_ids.add(first_cell)
            if len(cells) < 4:
                report.error(
                    "CHECKLIST-SUMMARY-ROW-FORMAT",
                    f"assessment summary row for '{first_cell}' has "
                    f"{len(cells)} cell(s); it must carry at least Control ID, "
                    "Title, Priority and Status",
                    relative,
                    line_no,
                )
                continue
            if cells[1] != control.title:
                report.error(
                    "CHECKLIST-SUMMARY-TITLE-MISMATCH",
                    f"assessment summary title for '{first_cell}' does not match control heading",
                    relative,
                    line_no,
                )
            priority_field = control.field("Priority")
            expected_priority = priority_field.value.strip() if priority_field else ""
            if expected_priority and cells[2] != expected_priority:
                report.error(
                    "CHECKLIST-SUMMARY-PRIORITY-MISMATCH",
                    f"assessment summary priority '{cells[2]}' for '{first_cell}' "
                    f"does not match '{expected_priority}'",
                    relative,
                    line_no,
                )
            status_cell = cells[3].strip("`").strip()
            if not status_cell:
                report.error(
                    "CHECKLIST-SUMMARY-STATUS-EMPTY",
                    f"assessment summary row for '{first_cell}' has an empty "
                    "Status cell; use NOT-TESTED until the control is assessed",
                    relative,
                    line_no,
                )
            elif status_cell not in ALLOWED_ASSESSMENT_STATUSES:
                report.error(
                    "INVALID-STATUS-VALUE",
                    f"invalid assessment status '{status_cell}'",
                    relative,
                    line_no,
                    hint="allowed values: " + ", ".join(ALLOWED_ASSESSMENT_STATUSES),
                )
            else:
                bucket_priority = cells[2] if cells[2] in derived_counts else expected_priority
                if bucket_priority in derived_counts:
                    derived_counts[bucket_priority][status_cell] += 1

        for control in doc.controls:
            if control.control_id not in summary_row_ids:
                report.error(
                    "CHECKLIST-SUMMARY-MISSING-CONTROL",
                    f"checklist assessment summary is missing control '{control.control_id}'",
                    relative,
                    control.line,
                )

        for priority in ALLOWED_PRIORITIES:
            expected = [derived_counts[priority][s] for s in ALLOWED_ASSESSMENT_STATUSES]
            if priority not in metric_lines:
                report.error(
                    "ASSESSMENT-COUNT-MISSING",
                    f"assessment summary has no metric line for priority "
                    f"'{priority}' (PASS / FAIL / PARTIAL / NOT-TESTED / N/A)",
                    relative,
                    doc.headings[summary_heading][2],
                )
                continue
            declared, metric_line_no = metric_lines[priority]
            if declared != expected:
                rendered_expected = " / ".join(str(value) for value in expected)
                rendered_declared = " / ".join(str(value) for value in declared)
                report.error(
                    "ASSESSMENT-COUNT-MISMATCH",
                    f"assessment summary counts for '{priority}' are "
                    f"{rendered_declared} but the table above gives "
                    f"{rendered_expected} (PASS / FAIL / PARTIAL / NOT-TESTED / N/A)",
                    relative,
                    metric_line_no,
                )


#: A heading token that looks like an attempted control identifier but is
#: not a well-formed one (wrong digit count, lowercase, trailing punctuation).
_LOOSE_CONTROL_TOKEN_RE = re.compile(
    r"^[A-Za-z]{2,5}-[A-Za-z0-9]{2,15}-\d+(?:\b|:)"
)


def _check_control_headings(doc: Document, report: Report) -> None:
    """Flag malformed control headings that the parser cannot see as controls.

    The parser only recognises headings matching ``CONTROL_HEADING_RE``
    exactly, so a heading such as ``### WEB-SESS-01 Short`` or a level-two
    ``## WEB-SESS-001 Title`` would otherwise vanish: no control, no
    duplicate, no registry finding. Inside the Security Checklist section of
    a checklist, every level-three heading must be a well-formed control
    heading; anywhere else, a heading that starts with an identifier-like
    token is treated as a malformed control heading.
    """
    relative = doc.rel_path
    section_start: int | None = None
    section_end: int | None = None
    for level, text, line in doc.headings:
        if level == 2 and text == "5. Security Checklist":
            section_start = line
        elif level == 2 and text == "6. Assessment Summary" and section_start is not None:
            section_end = line
            break

    parsed_control_lines = {control.line for control in doc.controls}
    for level, text, line in doc.headings:
        if line in parsed_control_lines:
            continue
        in_checklist_section = (
            section_start is not None
            and line > section_start
            and (section_end is None or line < section_end)
        )
        if in_checklist_section and level == 3:
            report.error(
                "CONTROL-ID-FORMAT",
                f"heading '{text}' in the Security Checklist section is not "
                "a well-formed control heading (expected "
                "'### DOMAIN-TOPIC-NNN Title')",
                relative,
                line,
                hint="control identifiers are DOMAIN-TOPIC-NNN with a "
                "three-digit number, followed by the control title",
            )
        elif level in (1, 2, 3, 4, 5, 6) and _LOOSE_CONTROL_TOKEN_RE.match(text):
            report.error(
                "CONTROL-ID-FORMAT",
                f"heading '{text}' looks like a control heading but is not "
                "well-formed (expected '### DOMAIN-TOPIC-NNN Title')",
                relative,
                line,
                hint="control identifiers are DOMAIN-TOPIC-NNN with a "
                "three-digit number, followed by the control title",
            )

    # Raw-line scan for heading-shaped pseudo-controls the parser never
    # records as headings: blockquoted/list-nested/indented ATX headings
    # (rendered as real headings inside <blockquote>/<li>). Prose bullets
    # merely mentioning an identifier (no '#') are not flagged.
    heading_lines = {line for _level, _text, line in doc.headings} | parsed_control_lines
    code_mask = _code_mask(doc)
    pseudo_re = re.compile(
        r"^\s*(?:>\s*|[-*+]\s+)?#{1,6}\s+"
        r"([A-Za-z]{2,5}-[A-Za-z0-9]{2,15}-\d+)\b"
    )
    for index, raw_line in enumerate(doc.lines):
        line_no = index + 1
        if code_mask[index] or line_no in heading_lines:
            continue
        if pseudo_re.match(raw_line):
            report.error(
                "CONTROL-ID-FORMAT",
                f"line looks like a control heading but is not a level-three "
                f"heading: '{raw_line.strip()[:80]}'",
                relative,
                line_no,
                hint="control identifiers are DOMAIN-TOPIC-NNN with a "
                "three-digit number, followed by the control title, as a "
                "plain '###' heading",
            )


def _check_control_fields(doc: Document, control: Control, report: Report) -> None:
    """Verify that a single control defines all eleven required fields."""
    present = {field.key for field in control.fields}

    for key, canonical in zip(REQUIRED_CONTROL_FIELD_KEYS, REQUIRED_CONTROL_FIELDS):
        if key not in present:
            report.error(
                "CONTROL-MISSING-FIELD",
                f"control {control.control_id} is missing the required field "
                f"'{canonical}'",
                doc.rel_path,
                control.line,
            )

    seen: dict[str, int] = {}
    for field in control.fields:
        if field.key not in ALLOWED_CONTROL_FIELD_KEYS:
            report.error(
                "CONTROL-UNKNOWN-FIELD",
                f"control {control.control_id} defines the unknown field "
                f"'{field.name}'; only the eleven required fields (plus "
                "the optional 'Remediation Note') are permitted",
                doc.rel_path,
                field.line,
                hint="remove the field or fold its content into a "
                "required field",
            )
        if field.key in seen:
            report.error(
                "CONTROL-DUPLICATE-FIELD",
                f"control {control.control_id} defines the field "
                f"'{field.name}' more than once",
                doc.rel_path,
                field.line,
            )
        seen[field.key] = field.line

        if field.is_empty:
            report.error(
                "CONTROL-EMPTY-FIELD",
                f"control {control.control_id} has an empty '{field.name}' field",
                doc.rel_path,
                field.line,
            )

    priority = control.field("Priority")
    if priority and priority.value.strip() not in ALLOWED_PRIORITIES:
        report.error(
            "CONTROL-INVALID-PRIORITY",
            f"control {control.control_id} has invalid Priority "
            f"'{priority.value.strip()}'",
            doc.rel_path,
            priority.line,
            hint="allowed values: " + ", ".join(ALLOWED_PRIORITIES),
        )

    verification = control.field("Verification Type")
    if verification and verification.value.strip() not in ALLOWED_VERIFICATION_TYPES:
        report.error(
            "CONTROL-INVALID-VERIFICATION-TYPE",
            f"control {control.control_id} has invalid Verification Type "
            f"'{verification.value.strip()}'",
            doc.rel_path,
            verification.line,
            hint="allowed values: " + ", ".join(ALLOWED_VERIFICATION_TYPES),
        )

    procedure = control.field("Verification Procedure")
    if procedure:
        # Numbered steps inside fenced code or inline code are examples,
        # not the procedure itself; blank them before looking for a step.
        raw_lines = [procedure.value] + procedure.continuation_lines
        body_mask = _strip_code_segments(raw_lines)
        body = "\n".join(
            "" if body_mask[i] else blank_inline_code(raw_line)
            for i, raw_line in enumerate(raw_lines)
        )
        if not re.search(r"^\s*\d+\.\s+\S", body, re.MULTILINE):
            report.error(
                "CONTROL-WEAK-PROCEDURE",
                f"control {control.control_id} has a Verification Procedure that "
                "does not contain a numbered step",
                doc.rel_path,
                procedure.line,
                hint="use a numbered list of concrete, executable steps",
            )

    references = control.field("References")
    if references:
        raw_lines = [references.value] + references.continuation_lines
        body_mask = _strip_code_segments(raw_lines)
        # URLs inside code (inline or fenced) are examples, not citations;
        # scheme matching is case-insensitive (``HTTPS://`` is valid).
        body = "\n".join(
            "" if body_mask[i] else blank_inline_code(raw_line)
            for i, raw_line in enumerate(raw_lines)
        )
        lowered = body.lower()
        if "https://" not in lowered:
            report.error(
                "CONTROL-MISSING-REFERENCE-URL",
                f"control {control.control_id} does not cite a source with an HTTPS URL",
                doc.rel_path,
                references.line,
            )
        if "http://" in lowered.replace("https://", ""):
            report.error(
                "CONTROL-INSECURE-REFERENCE-URL",
                f"control {control.control_id} cites an insecure 'http://' URL; use 'https://'",
                doc.rel_path,
                references.line,
            )


# --------------------------------------------------------------------------- #
# Check: assessment status values
# --------------------------------------------------------------------------- #


def check_assessment_statuses(documents: dict[str, Document], report: Report) -> None:
    """Validate the status values used in assessment summary tables."""
    status_pattern = re.compile(r"`(?P<status>[A-Z][A-Z0-9/-]*)`")

    for relative, doc in sorted(documents.items()):
        code_mask = _code_mask(doc)
        for index, line in enumerate(doc.lines):
            if code_mask[index] or not line.strip().startswith("|"):
                continue
            for match in status_pattern.finditer(line):
                value = match.group("status")
                if value in ALLOWED_ASSESSMENT_STATUSES:
                    continue
                if _looks_like_status_cell(value):
                    report.error(
                        "INVALID-STATUS-VALUE",
                        f"invalid assessment status '{value}'",
                        relative,
                        index + 1,
                        hint="allowed values: " + ", ".join(ALLOWED_ASSESSMENT_STATUSES),
                    )


def _looks_like_status_cell(value: str) -> bool:
    """True when a token is plausibly an assessment status rather than prose."""
    if value in ("PASS", "FAIL", "PARTIAL", "NOT-TESTED", "N/A"):
        return True
    stripped = value.replace("-", "").replace("/", "")
    return stripped in {
        "PASSED",
        "FAILED",
        "PARTIAL",
        "NOTTESTED",
        "NA",
        "NOTAPPLICABLE",
    }


# --------------------------------------------------------------------------- #
# Check: control identifier uniqueness and registry consistency
# --------------------------------------------------------------------------- #


def check_control_ids(
    documents: dict[str, Document],
    control_registry: dict[str, ControlRecord],
    report: Report,
) -> None:
    """Verify control identifier uniqueness, format and registry consistency."""
    definitions: dict[str, list[tuple[str, int]]] = {}

    for relative, doc in sorted(documents.items()):
        for control in doc.controls:
            definitions.setdefault(control.control_id, []).append(
                (relative, control.line)
            )
            if not CONTROL_ID_RE.match(control.control_id):
                report.error(
                    "CONTROL-ID-FORMAT",
                    f"'{control.control_id}' is not a valid control identifier "
                    "(expected DOMAIN-TOPIC-NNN)",
                    relative,
                    control.line,
                )
            domain_code = control.control_id.split("-")[0]
            if domain_code not in DOMAIN_CODES:
                report.error(
                    "CONTROL-ID-UNKNOWN-DOMAIN",
                    f"control identifier '{control.control_id}' uses an unknown "
                    f"domain code '{domain_code}'",
                    relative,
                    control.line,
                    hint="known domain codes: " + ", ".join(DOMAIN_CODES),
                )

    for control_id, locations in sorted(definitions.items()):
        if len(locations) > 1:
            rendered = ", ".join(f"{loc[0]}:{loc[1]}" for loc in locations)
            report.error(
                "DUPLICATE-CONTROL-ID",
                f"control identifier '{control_id}' is defined more than once",
                locations[0][0],
                locations[0][1],
                hint=f"other definitions: {rendered}",
            )

    # Every defined control must be present in the append-only registry, and
    # its registry state must match the review state of the document that
    # defines it. A control in a checklist that has not been independently
    # reviewed is registered as Draft, never as Published.
    expected_status: dict[str, str] = {}
    defined_meta: dict[str, tuple[str, str]] = {}
    for relative, doc in sorted(documents.items()):
        review_state = doc.metadata.get("Review State")
        derived = (
            REVIEW_STATE_CONTROL_STATUS.get(review_state.value.strip())
            if review_state
            else None
        )
        checklist_field = doc.metadata.get("Checklist ID")
        checklist_id = checklist_field.value.strip() if checklist_field else ""
        for control in doc.controls:
            if derived is not None:
                expected_status[control.control_id] = derived
            defined_meta.setdefault(control.control_id, (control.title, checklist_id))

    for control_id, locations in sorted(definitions.items()):
        record = control_registry.get(control_id)
        if record is None:
            report.error(
                "CONTROL-NOT-REGISTERED",
                f"control '{control_id}' is defined but missing from "
                "references/control-registry.csv",
                locations[0][0],
                locations[0][1],
                hint="run 'py -3 scripts/build-registry.py --update' to append it",
            )
            continue

        # A retired identifier is permanently unavailable: a document that
        # still defines it must be corrected by hand (remove the definition
        # or un-retire the row), which no automated synchronisation can do.
        # The drift comparisons below still run for retired rows (matching
        # the builder, which reports each field independently); only the
        # status expectation is inapplicable, since Retired is terminal.
        if record.status == "Retired":
            report.error(
                "RETIRED-CONTROL-DEFINED",
                f"control '{control_id}' is registered as Retired but is "
                "still defined in a document",
                locations[0][0],
                locations[0][1],
                hint="remove the definition (a retired identifier is never "
                "reused) or change the registry row back from Retired",
            )

        expected = expected_status.get(control_id)
        if (
            record.status != "Retired"
            and expected is not None
            and record.status != expected
        ):
            report.error(
                "REGISTRY-STATUS-MISMATCH",
                f"control '{control_id}' is registered as '{record.status}' but "
                f"the checklist that defines it is at a review state that "
                f"implies '{expected}'",
                "references/control-registry.csv",
                hint="run 'py -3 scripts/build-registry.py --update' to "
                "synchronise the registry with the documents",
            )

        # The remaining registry fields must mirror the defining document.
        # Attributes are read defensively so that lightweight test doubles
        # lacking a field skip that comparison instead of failing it.
        defined_title, defined_checklist = defined_meta.get(control_id, ("", ""))
        registry_title = getattr(record, "title", None)
        if registry_title is not None and defined_title and registry_title != defined_title:
            report.error(
                "REGISTRY-TITLE-MISMATCH",
                f"control '{control_id}' is registered with title "
                f"'{registry_title}' but the defining heading reads "
                f"'{defined_title}'",
                "references/control-registry.csv",
                hint="run 'py -3 scripts/build-registry.py --update' to "
                "synchronise the registry with the documents",
            )
        registry_checklist = getattr(record, "checklist_id", None)
        if (
            registry_checklist is not None
            and defined_checklist
            and registry_checklist != defined_checklist
        ):
            report.error(
                "REGISTRY-CHECKLIST-MISMATCH",
                f"control '{control_id}' is registered under checklist "
                f"'{registry_checklist}' but is defined in '{defined_checklist}'",
                "references/control-registry.csv",
                hint="run 'py -3 scripts/build-registry.py --update' to "
                "synchronise the registry with the documents",
            )
        registry_domain = getattr(record, "domain_code", None)
        identifier_domain = control_id.split("-", 1)[0]
        if registry_domain is not None and registry_domain != identifier_domain:
            report.error(
                "REGISTRY-DOMAIN-MISMATCH",
                f"control '{control_id}' is registered with domain code "
                f"'{registry_domain}' but its identifier implies "
                f"'{identifier_domain}'",
                "references/control-registry.csv",
            )

    # Every registry entry must correspond to a defined control, or be an
    # explicit reservation or retirement.
    defined_ids = set(definitions)
    for control_id, record in sorted(control_registry.items()):
        if not CONTROL_ID_RE.match(control_id) or (
            control_id.split("-", 1)[0] not in DOMAIN_CODES
        ):
            report.error(
                "REGISTRY-INVALID-ID",
                f"registry control_id '{control_id}' is not a valid control "
                "identifier (expected DOMAIN-TOPIC-NNN with a known domain code)",
                "references/control-registry.csv",
            )
        # Registry integrity applies to every row — including Reserved
        # advance allocations and orphans, whose dates/domain the
        # defined-control comparisons above never see. A bogus Reserved
        # row (bad dates, wrong domain code) must fail here, not only
        # in the builder.
        first = getattr(record, "first_published", "") or ""
        last = getattr(record, "last_reviewed", "") or ""
        if _is_future_iso_date(first) or _is_future_iso_date(last):
            report.error(
                "REGISTRY-FUTURE-DATES",
                f"control '{control_id}' has registry dates in the future "
                f"(first_published='{first}', last_reviewed='{last}')",
                "references/control-registry.csv",
            )
        if not _is_iso_date(first) or not _is_iso_date(last) or last < first:
            report.error(
                "REGISTRY-INVALID-DATES",
                f"control '{control_id}' has invalid registry dates "
                f"(first_published='{first}', last_reviewed='{last}'); "
                "expected YYYY-MM-DD with last_reviewed not preceding "
                "first_published",
                "references/control-registry.csv",
            )
        registry_domain_all = getattr(record, "domain_code", None)
        if (
            control_id not in defined_ids
            and registry_domain_all is not None
            and registry_domain_all != control_id.split("-", 1)[0]
        ):
            report.error(
                "REGISTRY-DOMAIN-MISMATCH",
                f"control '{control_id}' is registered with domain code "
                f"'{registry_domain_all}' but its identifier implies "
                f"'{control_id.split('-', 1)[0]}'",
                "references/control-registry.csv",
            )
        if record.status not in ALLOWED_CONTROL_STATUSES:
            report.error(
                "REGISTRY-INVALID-STATUS",
                f"control '{control_id}' has invalid registry status "
                f"'{record.status}'",
                "references/control-registry.csv",
                hint="allowed values: " + ", ".join(ALLOWED_CONTROL_STATUSES),
            )
        successor_id = getattr(record, "successor_id", None)
        if successor_id:
            if successor_id == control_id:
                report.error(
                    "REGISTRY-INVALID-SUCCESSOR",
                    f"control '{control_id}' names itself as its successor",
                    "references/control-registry.csv",
                )
            elif successor_id not in control_registry:
                report.error(
                    "REGISTRY-INVALID-SUCCESSOR",
                    f"control '{control_id}' names successor '{successor_id}' "
                    "which is not present in the registry",
                    "references/control-registry.csv",
                )
        if control_id not in defined_ids and record.status in {
            "Draft",
            "Published",
        }:
            report.error(
                "REGISTRY-ORPHAN-ALLOCATED",
                f"control '{control_id}' is registered as '{record.status}' but "
                "is not defined in any document",
                "references/control-registry.csv",
            )
        if control_id in defined_ids and record.status == "Reserved":
            report.error(
                "REGISTRY-RESERVED-BUT-DEFINED",
                f"control '{control_id}' is still reserved in the registry but "
                "is defined in a document; the reservation has been allocated",
                "references/control-registry.csv",
                hint="run 'py -3 scripts/build-registry.py --update' to "
                "promote the reservation",
            )

    for control_id in sorted(successor_cycle_ids(control_registry)):
        report.error(
            "REGISTRY-SUCCESSOR-CYCLE",
            f"control '{control_id}' is part of a successor cycle in the registry",
            "references/control-registry.csv",
            hint="successor chains must terminate; break the cycle by fixing "
            "the successor_id of one row in the cycle",
        )

    _check_control_title_similarity(documents, report)


_TITLE_STOP_WORDS = frozenset(
    {
        "a",
        "all",
        "an",
        "and",
        "are",
        "be",
        "by",
        "for",
        "from",
        "in",
        "is",
        "must",
        "of",
        "on",
        "or",
        "the",
        "to",
        "using",
        "via",
        "with",
    }
)


def _check_control_title_similarity(
    documents: dict[str, Document],
    report: Report,
) -> None:
    """Detect duplicate or near-duplicate control titles within a domain code."""
    by_domain: dict[str, list[tuple[str, str, str, int, set[str], str]]] = {}
    for relative, doc in sorted(documents.items()):
        for control in doc.controls:
            domain_code = control.control_id.split("-")[0]
            normalised = re.sub(r"[^a-z0-9]+", " ", control.title.lower()).strip()
            tokens = set(re.findall(r"[a-z0-9]+", control.title.lower())) - _TITLE_STOP_WORDS
            by_domain.setdefault(domain_code, []).append(
                (control.control_id, control.title, relative, control.line, tokens, normalised)
            )

    for items in by_domain.values():
        for i, first in enumerate(items):
            id_a, title_a, rel_a, line_a, tokens_a, norm_a = first
            for second in items[i + 1 :]:
                id_b, title_b, rel_b, line_b, tokens_b, norm_b = second
                if id_a == id_b:
                    continue
                if norm_a and norm_a == norm_b:
                    report.error(
                        "CONTROL-DUPLICATE-TITLE",
                        f"control '{id_b}' repeats the title of '{id_a}': '{title_b}'",
                        rel_b,
                        line_b,
                        hint=f"differentiate from '{id_a}' in {rel_a}:{line_a}",
                    )
                    continue
                if len(tokens_a) < 3 or len(tokens_b) < 3:
                    continue
                union = tokens_a | tokens_b
                similarity = len(tokens_a & tokens_b) / len(union)
                if similarity >= 0.80:
                    report.warning(
                        "CONTROL-SIMILAR-TITLE",
                        f"control '{id_b}' ('{title_b}') is highly similar to "
                        f"'{id_a}' ('{title_a}')",
                        rel_b,
                        line_b,
                        hint=f"verify '{id_b}' is distinct from '{id_a}' in {rel_a}:{line_a}",
                    )


def check_control_references(
    documents: dict[str, Document],
    control_registry: dict[str, ControlRecord],
    report: Report,
) -> None:
    """Verify that every control identifier referenced in prose is known.

    Only Markdown prose is scanned, and only tokens whose first segment is a
    registered domain code are treated as control identifiers. This prevents
    unrelated three-part uppercase tokens — source identifiers, publication
    numbers, placeholder examples — from being misread as control references.

    Inline code spans are scanned as well as prose: a citation in
    backticks (`` `WEB-AUTH-999` ``) still displays to readers, so
    blanking code spans must not make it invisible. Fenced blocks remain
    exempt (worked examples). No template exemption is needed: the
    templates' example identifiers either name defined controls
    (``WEB-AUTH-001``) or use non-domain placeholders (``DOMAIN-TOPIC-001``).

    A reference must resolve to a control *defined in a document*, not
    merely to a registry row: citing a ``Reserved`` (allocated, unwritten)
    or ``Retired`` (withdrawn) identifier points readers at a control
    that does not exist.
    """
    defined = _defined_control_ids(documents)
    for relative, doc in sorted(documents.items()):
        if not relative.endswith(".md"):
            continue
        seen: set[tuple[str, int]] = set()

        def _scan(text: str, line_number: int) -> None:
            for match in CONTROL_ID_TOKEN_RE.finditer(_strip_zero_width(text)):
                control_id = match.group(1)
                if control_id.split("-")[0] not in DOMAIN_CODES:
                    continue
                if control_id in defined:
                    continue
                if (control_id, line_number) in seen:
                    continue
                seen.add((control_id, line_number))
                record = control_registry.get(control_id)
                if record is not None:
                    report.error(
                        "REFERENCE-TO-UNDEFINED-CONTROL",
                        f"reference to control identifier '{control_id}' "
                        f"which is registered as '{record.status}' but is "
                        "not defined in any document; only defined "
                        "controls may be cited",
                        relative,
                        line_number,
                        hint=(
                            "cite a defined control instead, or define "
                            "this control before referencing it"
                        ),
                    )
                else:
                    report.error(
                        "UNKNOWN-CONTROL-REFERENCE",
                        f"reference to undefined control identifier '{control_id}'",
                        relative,
                        line_number,
                        hint=(
                            "define the control in a checklist and append it to "
                            "references/control-registry.csv"
                        ),
                    )

        for index, line in enumerate(_prose_lines(doc)):
            _scan(line, index + 1)
        for line_number, span_text in inline_code_spans(doc.lines):
            _scan(span_text, line_number)


# --------------------------------------------------------------------------- #
# Check: internal links
# --------------------------------------------------------------------------- #


def _check_internal_target(
    root: Path,
    relative: str,
    doc: Document,
    documents: dict[str, Document],
    target: str,
    line: int | None,
    report: Report,
) -> None:
    """Verify one relative internal link target and optional heading anchor."""
    if not target:
        report.error(
            "EMPTY-LINK",
            "link has an empty destination",
            relative,
            line,
            hint="give the link a target or remove the brackets",
        )
        return
    if _is_external(target):
        return
    if target.startswith("/"):
        # Root-absolute links resolve differently on GitHub, on the
        # MkDocs site (which may be served under a sub-path) and on a
        # local checkout; require an explicit relative path.
        report.error(
            "ROOT-ABSOLUTE-LINK",
            f"link target is root-absolute: {target}; use a relative path",
            relative,
            line,
        )
        if _resolve_link(root, doc.path, target) is None:
            report.error(
                "BROKEN-LINK",
                f"internal link target does not exist: {target}",
                relative,
                line,
            )
        return
    resolved = _resolve_link(root, doc.path, target)
    if resolved is None:
        report.error(
            "BROKEN-LINK",
            f"internal link target does not exist: {target}",
            relative,
            line,
        )
        return
    if resolved.suffix.lower() == ".md" and "#" in target:
        anchor = ANCHOR_RE.match("#" + target.split("#", 1)[1])
        if anchor:
            # ``resolved`` is fully resolved; the caller's root may not be
            # (symlinked/short-name roots), so fall back to the resolved
            # root when the direct relative lookup misses. Fragment
            # comparison is exact: GitHub heading ids are lowercase and
            # fragment matching does not fold case.
            target_doc = documents.get(_rel(root, resolved)) or documents.get(
                _rel(root.resolve(), resolved)
            )
            fragment = unquote(anchor.group("anchor"))
            if target_doc is None:
                report.warning(
                    "ANCHOR-UNVERIFIED",
                    f"anchor '{target}' could not be verified: the target "
                    "document is not part of the validated document set",
                    relative,
                    line,
                )
            else:
                in_github = fragment in target_doc.anchors()
                in_mkdocs = fragment in target_doc.mkdocs_anchors()
                # Only matters for pages actually published on the site;
                # root documents (CHANGELOG.md, README.md, …) render on
                # GitHub only, where the GitHub slug is the correct one.
                try:
                    resolved.relative_to(_resolved_root(root) / "docs")
                    on_site = True
                except ValueError:
                    on_site = False
                if in_github and in_mkdocs:
                    pass
                elif in_github:
                    if on_site:
                        report.warning(
                            "ANCHOR-SITE-SLUG",
                            f"anchor '{target}' matches the GitHub-style anchor but "
                            "not the published site's MkDocs slug for that heading; "
                            "it will not scroll on the rendered site",
                            relative,
                            line,
                            hint="use the MkDocs slug (single hyphens where punctuation "
                            "sat between spaces) for links meant for the site",
                        )
                elif in_mkdocs:
                    # Correct on the site, wrong on GitHub — still valid for
                    # site readers, so this is advisory only.
                    report.warning(
                        "ANCHOR-GITHUB-SLUG",
                        f"anchor '{target}' matches the published site's MkDocs "
                        "slug but not the GitHub-style anchor; it will not "
                        "scroll when the same file is viewed on GitHub",
                        relative,
                        line,
                    )
                else:
                    # Promoted from warning: the corpus is clean under
                    # --strict, so a broken anchor is simply a defect.
                    report.error(
                        "BROKEN-ANCHOR",
                        f"anchor '{target}' does not match any heading in "
                        f"{_rel(root, resolved)}",
                        relative,
                        line,
                    )


def check_internal_links(
    root: Path, documents: dict[str, Document], report: Report
) -> None:
    """Verify that every relative Markdown link resolves."""
    for relative, doc in sorted(documents.items()):
        for target, line in doc.links:
            _check_internal_target(root, relative, doc, documents, target, line, report)
        for _label, target in sorted(doc.reference_links.items()):
            _check_internal_target(root, relative, doc, documents, target, None, report)
        for label, line in doc.reference_usages:
            if label not in doc.reference_links:
                report.error(
                    "UNDEFINED-REFERENCE",
                    f"reference-style link label '{label}' is used but never "
                    "defined in this document",
                    relative,
                    line,
                )


def _is_external(target: str) -> bool:
    """True when a link target points outside the repository.

    Only known URL schemes count as external. An arbitrary scheme-like
    prefix (``foo:bar.md``) is treated as a (broken) internal target and
    reported, instead of silently escaping link checking.
    """
    if target.startswith("//"):
        return True
    try:
        parsed = urlparse(target)
    except ValueError:
        return False
    return parsed.scheme.lower() in ("http", "https", "mailto", "tel", "ftp")


@lru_cache(maxsize=None)
def _dir_entry_names(directory: str) -> frozenset[str]:
    """Return the entry names of ``directory``.

    Directory listings are immutable for the duration of a validation
    run; caching them keeps the case-exact component check in
    :func:`_path_case_matches` cheap.
    """
    try:
        return frozenset(entry.name for entry in Path(directory).iterdir())
    except OSError:
        return frozenset()


def _path_case_matches(lexical: Path, root: Path) -> bool:
    """Return whether every component of ``lexical`` matches on-disk case.

    ``Path.exists()`` is case-insensitive on default Windows/NTFS, so a
    link to ``Guide.md`` would pass locally while failing on the
    case-sensitive filesystems that serve the site. Comparing each
    lexical component against the actual directory entries catches the
    wrong-case link on every platform.

    Only components below ``root`` are checked: ancestors of the root
    are outside the repository (the containment check in
    :func:`_resolve_link` rejects escapes separately), and consulting
    their listings would also make the cached listings stale across
    the per-test temporary roots used by the test suite.
    """
    try:
        relative = lexical.relative_to(root)
    except ValueError:
        return True
    current = root
    for part in relative.parts:
        if part in (".", ".."):
            continue
        if part not in _dir_entry_names(str(current)):
            return False
        current = current / part
    return True


#: Successful resolutions memoised for the process: the same
#: ``(root, source, target)`` is otherwise resolved twice per validation
#: run (internal-link check and orphan check), each time paying for two
#: filesystem ``resolve()`` calls. Only successes are cached, so a file
#: created after a failed probe is still found on a later call.
_RESOLVE_CACHE: dict[tuple[Path, Path, str], Path] = {}
_ROOT_RESOLVE_CACHE: dict[Path, Path] = {}


def _resolved_root(root: Path) -> Path:
    cached = _ROOT_RESOLVE_CACHE.get(root)
    if cached is None:
        cached = root.resolve()
        _ROOT_RESOLVE_CACHE[root] = cached
    return cached


def clear_link_caches() -> None:
    """Drop all link-resolution caches.

    The caches memoise filesystem state (directory listings, resolved
    paths) for the duration of one validation run; without clearing,
    a long-lived process that validates again after files are created,
    deleted, or retargeted would keep seeing the stale filesystem.
    Entry points that start a fresh run call this first.
    """
    _RESOLVE_CACHE.clear()
    _ROOT_RESOLVE_CACHE.clear()
    _dir_entry_names.cache_clear()


def _resolve_link(root: Path, source: Path, target: str) -> Path | None:
    """Resolve a relative link target to an existing path, or ``None``.

    A link to a directory resolves to the directory itself: GitHub renders a
    directory listing, and the repository has no ``index.md`` in every
    directory.
    """
    cache_key = (root, source, target)
    cached = _RESOLVE_CACHE.get(cache_key)
    if cached is not None:
        return cached
    resolved = _resolve_link_uncached(root, source, target)
    if resolved is not None:
        _RESOLVE_CACHE[cache_key] = resolved
    return resolved


def _resolve_link_uncached(root: Path, source: Path, target: str) -> Path | None:
    path_part = unquote(target.split("#", 1)[0])
    if not path_part:
        return source
    if path_part.startswith("/"):
        lexical = root / path_part.lstrip("/")
    else:
        lexical = source.parent / path_part
    # Normalise ``.``/``..`` lexically first so the case check below walks
    # the components the link actually names.
    lexical = Path(os.path.normpath(str(lexical)))
    if not _path_case_matches(lexical, root):
        return None
    # Both branches resolve before the containment check: without
    # ``resolve()`` the lexical ``relative_to`` test is fooled by ``..``
    # segments (e.g. ``/../outside.md`` would escape the repository) and
    # by symlinks. resolve() can also raise RuntimeError on a symlink
    # loop; that is an unresolvable link, not a validator crash.
    try:
        candidate = lexical.resolve()
        candidate.relative_to(_resolved_root(root))
    except (ValueError, RuntimeError, OSError):
        return None
    if candidate.is_dir():
        return candidate
    if candidate.exists():
        return candidate
    return None


# --------------------------------------------------------------------------- #
# Check: source registry coverage
# --------------------------------------------------------------------------- #


def _is_iso_date(value: str) -> bool:
    """True when ``value`` is a valid ``YYYY-MM-DD`` calendar date."""
    import datetime

    try:
        datetime.date.fromisoformat(value.strip())
    except ValueError:
        return False
    return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value.strip()))


def _is_future_iso_date(value: str) -> bool:
    """True when ``value`` is a valid ISO date strictly after today."""
    import datetime

    if not _is_iso_date(value):
        return False
    return datetime.date.fromisoformat(value.strip()) > datetime.date.today()


def _is_partial_iso_date(value: str) -> bool:
    """True when ``value`` is a valid ``YYYY``, ``YYYY-MM`` or ``YYYY-MM-DD``."""
    import datetime

    text = value.strip()
    if re.fullmatch(r"\d{4}", text):
        return 1 <= int(text) <= 9999
    if re.fullmatch(r"\d{4}-\d{2}", text):
        year, month = int(text[:4]), int(text[5:])
        return 1 <= month <= 12
    return _is_iso_date(text)


def _normalised_source_name(name: str) -> str:
    """Normalise a source name for duplicate detection."""
    return re.sub(r"\s+", " ", name.strip().lower()).rstrip(".,;:!?")


def check_source_registry(
    documents: dict[str, Document],
    sources: list[SourceRecord],
    report: Report,
) -> None:
    """Verify registry integrity and that external links are registered."""
    seen_ids: set[str] = set()
    seen_names: set[str] = set()
    seen_urls: dict[str, str] = {}
    for source in sources:
        if not source.source_id:
            report.error(
                "SOURCE-REGISTRY-EMPTY-ID",
                "source registry row has no source_id",
                "references/source-registry.csv",
            )
            continue
        if source.source_id in seen_ids:
            report.error(
                "SOURCE-REGISTRY-DUPLICATE",
                f"duplicate source_id '{source.source_id}'",
                "references/source-registry.csv",
            )
        seen_ids.add(source.source_id)

        if source.status not in ALLOWED_SOURCE_STATUSES:
            report.error(
                "SOURCE-REGISTRY-STATUS",
                f"source '{source.source_id}' has invalid status '{source.status}'",
                "references/source-registry.csv",
                hint="allowed values: " + ", ".join(ALLOWED_SOURCE_STATUSES),
            )
        if not source.name:
            report.error(
                "SOURCE-REGISTRY-NO-NAME",
                f"source '{source.source_id}' has no name",
                "references/source-registry.csv",
            )
        elif _normalised_source_name(source.name) in seen_names:
            report.error(
                "SOURCE-REGISTRY-DUPLICATE-NAME",
                f"duplicate source name '{source.name}' (names are compared "
                "case-insensitively, ignoring whitespace runs and trailing "
                "punctuation)",
                "references/source-registry.csv",
            )
        else:
            seen_names.add(_normalised_source_name(source.name))
        if not source.canonical_url:
            report.error(
                "SOURCE-REGISTRY-NO-URL",
                f"source '{source.source_id}' has no canonical URL",
                "references/source-registry.csv",
            )
        else:
            try:
                parsed = urlparse(source.canonical_url)
            except ValueError:
                # urlparse raises on malformed bracketed hosts
                # (e.g. https://[::1/path); report it as an invalid URL
                # finding instead of crashing the whole validation.
                parsed = None
            if parsed is None or parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
                report.error(
                    "SOURCE-REGISTRY-INVALID-URL",
                    f"source '{source.source_id}' has an invalid canonical "
                    f"URL '{source.canonical_url}' (expected an absolute "
                    "http(s) URL)",
                    "references/source-registry.csv",
                )
            normalised_url = normalize_url(source.canonical_url)
            if normalised_url in seen_urls:
                report.error(
                    "SOURCE-REGISTRY-DUPLICATE-URL",
                    f"sources '{seen_urls[normalised_url]}' and "
                    f"'{source.source_id}' share the canonical URL "
                    f"'{source.canonical_url}'",
                    "references/source-registry.csv",
                )
            else:
                seen_urls[normalised_url] = source.source_id
        if not source.verification_date:
            report.error(
                "SOURCE-REGISTRY-NO-VERIFICATION-DATE",
                f"source '{source.source_id}' has no verification date",
                "references/source-registry.csv",
                hint="every source must record when it was last verified",
            )
        elif not _is_iso_date(source.verification_date):
            report.error(
                "SOURCE-REGISTRY-INVALID-DATE",
                f"source '{source.source_id}' has an invalid verification "
                f"date '{source.verification_date}' (expected YYYY-MM-DD)",
                "references/source-registry.csv",
            )
        elif _is_future_iso_date(source.verification_date):
            report.error(
                "SOURCE-REGISTRY-FUTURE-DATE",
                f"source '{source.source_id}' has a verification date in "
                f"the future ('{source.verification_date}')",
                "references/source-registry.csv",
            )
        if source.publication_date and not _is_partial_iso_date(source.publication_date):
            report.error(
                "SOURCE-REGISTRY-INVALID-DATE",
                f"source '{source.source_id}' has an invalid publication "
                f"date '{source.publication_date}' (expected YYYY, YYYY-MM "
                "or YYYY-MM-DD)",
                "references/source-registry.csv",
            )
        if not source.license:
            report.error(
                "SOURCE-REGISTRY-NO-LICENSE",
                f"source '{source.source_id}' has no license recorded",
                "references/source-registry.csv",
            )

    known_urls = registered_urls(sources)
    for relative, doc in sorted(documents.items()):
        # The source registry governs the standards that the checklists cite.
        # Repository governance documents legitimately link to resources that
        # are not standards — a code of conduct, a contribution guide — so they
        # are not subject to this check.
        if not relative.startswith("docs/"):
            continue
        candidates: list[tuple[str, int | None]] = list(doc.bare_urls)
        for target, line in doc.links:
            if target.lower().startswith(("http://", "https://")):
                candidates.append((target, line))
        for _label, target in sorted(doc.reference_links.items()):
            if target.lower().startswith(("http://", "https://")):
                candidates.append((target, None))

        seen_url_lines: set[tuple[str, int | None]] = set()
        for url, line in candidates:
            if (url, line) in seen_url_lines:
                continue
            seen_url_lines.add((url, line))
            normalised = normalize_url(url)
            if normalised in known_urls:
                continue
            if _url_is_registered_under_root(normalised, known_urls):
                continue
            # Promoted from warning: the corpus is clean under
            # --strict, and every cited URL must be registered.
            report.error(
                "UNREGISTERED-SOURCE-URL",
                f"external URL is not recorded in the source registry: {url}",
                relative,
                line,
                hint=(
                    "add it to references/source-registry.csv, or cite the "
                    "source by its registered canonical URL"
                ),
            )


def check_source_markdown_sync(
    root: Path,
    sources: list[SourceRecord],
    report: Report,
) -> None:
    """Verify that docs/references/source-registry.md matches source-registry.csv."""
    from .sources import build_source_markdown

    target = root / "docs" / "references" / "source-registry.md"
    if not target.is_file():
        report.error(
            "SOURCE-MARKDOWN-MISSING",
            "docs/references/source-registry.md is missing",
            "docs/references/source-registry.md",
            hint="run 'py -3 scripts/build-registry.py --sources'",
        )
        return
    expected = build_source_markdown(sources)
    try:
        actual = target.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        report.error(
            "SOURCE-MARKDOWN-UNREADABLE",
            f"cannot read docs/references/source-registry.md: {error}",
            "docs/references/source-registry.md",
        )
        return
    if actual != expected:
        report.error(
            "SOURCE-MARKDOWN-OUT-OF-SYNC",
            "docs/references/source-registry.md is out of sync with source-registry.csv",
            "docs/references/source-registry.md",
            hint="run 'py -3 scripts/build-registry.py --sources'",
        )


def _url_is_registered_under_root(url: str, known_urls: set[str]) -> bool:
    """True when ``url`` is a sub-path of a registered canonical URL."""
    for known in known_urls:
        if url.startswith(known + "/"):
            return True
    return False


# --------------------------------------------------------------------------- #
# Check: ASVS citation authenticity
# --------------------------------------------------------------------------- #


def check_asvs_citations(
    documents: dict[str, Document], asvs_requirements: dict[str, str], report: Report
) -> None:
    """Verify that every ASVS citation names a real requirement.

    Prose and inline code spans are both scanned (a backticked citation
    still displays to readers); fenced blocks remain exempt. Zero-width
    characters are stripped first so they cannot split a citation token.
    """
    if not asvs_requirements:
        report.error(
            "ASVS-EXPORT-MISSING",
            "the vendored ASVS requirement list could not be loaded; ASVS "
            "citations cannot be verified",
            f"references/vendor/asvs-{ASVS_VERSION}-requirements.csv",
            hint=(
                "see references/vendor/README.md for the update procedure"
            ),
        )
        return

    vendored_path = f"references/vendor/asvs-{ASVS_VERSION}-requirements.csv"
    for relative, doc in sorted(documents.items()):
        seen_citations: set[tuple[str | None, str, int]] = set()

        def _verify(
            version: str | None, requirement: str, line_number: int
        ) -> None:
            # A bare lowercase ``ASVS v5.0.0`` names the vendored
            # edition itself, not requirement V5.0.0; it is the one
            # bare form that is a version mention, not a citation.
            if (
                version is None
                and requirement == "v" + ASVS_VERSION
            ):
                return
            normalised = "V" + requirement[1:]
            key = (version, normalised, line_number)
            if key in seen_citations:
                return
            seen_citations.add(key)
            # A bare citation (``ASVS V6.2.1``) names no version; it is
            # read against the vendored edition. Any version that is
            # named must be the vendored one.
            if version is not None and version != ASVS_VERSION:
                report.error(
                    "ASVS-UNKNOWN-VERSION",
                    f"ASVS citation uses version {version}, but the "
                    f"vendored requirement list is version {ASVS_VERSION}",
                    relative,
                    line_number,
                )
            elif normalised not in asvs_requirements:
                # Requirement identifiers are canonical with an
                # uppercase V; a lowercase citation of a real
                # requirement verifies, while an invented one (or a
                # four-part form such as V1.1.1.4) is reported.
                report.error(
                    "ASVS-UNKNOWN-REQUIREMENT",
                    f"ASVS requirement '{requirement}' does not exist in "
                    f"ASVS {ASVS_VERSION}",
                    relative,
                    line_number,
                    hint=(
                        "check the requirement identifier against "
                        + vendored_path
                    ),
                )

        def _scan(text: str, line_of) -> None:
            for match in ASVS_CITATION_RE.finditer(_strip_zero_width(text)):
                groups = match.groupdict()
                version = groups.get("version") or groups.get("version_bare")
                requirement = (
                    groups.get("req")
                    or groups.get("req_bare")
                    or groups.get("req_bare2")
                )
                if not requirement:
                    continue
                # ``ASVS V6.2.5/V6.2.10`` is two bare requirements,
                # not version 6.2.5: an uppercase-V "version" that is
                # not the vendored edition is really a requirement,
                # and both sides must verify.
                if (
                    groups.get("vmark") == "V"
                    and version is not None
                    and version != ASVS_VERSION
                    and groups.get("req")
                ):
                    _verify(None, "V" + version, line_of(match.start()))
                    _verify(None, requirement, line_of(match.start()))
                else:
                    _verify(version, requirement, line_of(match.start()))

        # Search the joined prose so a citation wrapped across physical
        # lines (the norm at the repository's line width) is still seen.
        prose_lines = [_strip_zero_width(line) for line in _prose_lines(doc)]
        joined = "\n".join(prose_lines)
        line_starts: list[int] = []
        offset = 0
        for prose_line in prose_lines:
            line_starts.append(offset)
            offset += len(prose_line) + 1

        def _line_of(position: int) -> int:
            import bisect

            return bisect.bisect_right(line_starts, position)

        _scan(joined, _line_of)
        for line_number, span_text in inline_code_spans(doc.lines):
            _scan(span_text, lambda _pos, ln=line_number: ln)


# --------------------------------------------------------------------------- #
# Check: mappings
# --------------------------------------------------------------------------- #


def check_mappings(
    root: Path,
    documents: dict[str, Document],
    control_registry: dict[str, ControlRecord] | None,
    asvs_requirements: dict[str, str] | None,
    report: Report,
    sources: list[SourceRecord] | None = None,
) -> None:
    """Validate every mapping file in ``mappings/``.

    ``sources`` is the already-loaded source registry when the caller has
    one. Passing ``None`` for any of the three registries means "could
    not be loaded; the caller already reported the root cause", and the
    dependent sub-check is skipped — with an empty substitute registry
    every mapping row would cascade into an unknown-control /
    unknown-standard / unknown-requirement finding.
    """
    expected_header = [
        "internal_control_id",
        "external_standard",
        "external_control_id",
        "external_version",
        "relationship",
        "notes",
    ]
    standard_names = (
        {source.name for source in sources} if sources is not None else None
    )
    defined_control_ids = _defined_control_ids(documents)

    docs_mapping_dir = root / "docs" / "mappings"
    root_mapping_dir = root / "mappings"
    if docs_mapping_dir.exists() and root_mapping_dir.exists():
        report.error(
            "MAPPING-AMBIGUOUS-DIRECTORY",
            "both docs/mappings/ and mappings/ exist; remove one so the "
            "checked set is unambiguous",
            "docs/mappings",
        )
    mapping_dir = docs_mapping_dir if docs_mapping_dir.exists() else root_mapping_dir
    mapping_files = sorted(mapping_dir.glob("*.csv")) if mapping_dir.exists() else []
    if mapping_dir.exists() and not mapping_files:
        report.error(
            "MAPPING-EMPTY-DIRECTORY",
            f"mapping directory {_rel(root, mapping_dir)} contains no CSV "
            "mapping files",
            _rel(root, mapping_dir),
        )
    for path in mapping_files:
        relative = _rel(root, path)
        try:
            rows = read_csv_rows(path)
        except (FileNotFoundError, ValueError, OSError) as error:
            report.error(
                "MAPPING-UNREADABLE",
                f"cannot read mapping file: {error}",
                relative,
            )
            continue

        try:
            with path.open("r", encoding="utf-8-sig", newline="") as handle:
                import csv

                reader = csv.reader(handle)
                header = next(reader, [])
        except OSError as error:
            report.error(
                "MAPPING-UNREADABLE",
                f"cannot read mapping file: {error}",
                relative,
            )
            continue
        if header != expected_header:
            report.error(
                "MAPPING-BAD-HEADER",
                "mapping file header does not match the specification",
                relative,
                hint="expected: " + ",".join(expected_header),
            )
            continue

        seen: set[tuple[str, str, str]] = set()
        for index, row in enumerate(rows):
            # Physical line number recorded by the CSV reader; blank lines
            # skipped by DictReader must not shift later rows.
            try:
                line_number = int(row.get("_line", index + 2))
            except ValueError:
                line_number = index + 2
            internal = row.get("internal_control_id", "")
            standard = row.get("external_standard", "")
            external_id = row.get("external_control_id", "")
            version = row.get("external_version", "")
            relationship = row.get("relationship", "")
            notes = row.get("notes", "")

            if control_registry is not None and internal not in control_registry:
                report.error(
                    "MAPPING-UNKNOWN-CONTROL",
                    f"mapping references unknown internal control '{internal}'",
                    relative,
                    line_number,
                )
            elif (
                control_registry is not None
                and internal not in defined_control_ids
            ):
                # A registry row alone is not mappable: Reserved means
                # allocated-but-unwritten and Retired means withdrawn,
                # so mapping either points at a control that does not
                # exist for readers.
                record = control_registry[internal]
                report.error(
                    "MAPPING-UNDEFINED-CONTROL",
                    f"mapping references internal control '{internal}' "
                    f"which is registered as '{record.status}' but is "
                    "not defined in any document; only defined controls "
                    "may be mapped",
                    relative,
                    line_number,
                )
            if standard_names is not None and standard not in standard_names:
                report.error(
                    "MAPPING-UNKNOWN-STANDARD",
                    f"mapping references unknown external standard '{standard}'",
                    relative,
                    line_number,
                    hint="use the standard name exactly as recorded in the source registry",
                )
            if not external_id:
                report.error(
                    "MAPPING-MISSING-EXTERNAL-ID",
                    "mapping row has no external_control_id",
                    relative,
                    line_number,
                )
            if not version:
                report.error(
                    "MAPPING-MISSING-VERSION",
                    "mapping row has no external_version",
                    relative,
                    line_number,
                )
            if relationship not in ALLOWED_MAPPING_RELATIONSHIPS:
                report.error(
                    "MAPPING-INVALID-RELATIONSHIP",
                    f"invalid mapping relationship '{relationship}'",
                    relative,
                    line_number,
                    hint="allowed values: " + ", ".join(ALLOWED_MAPPING_RELATIONSHIPS),
                )
            if relationship in ("Partial", "Related") and not notes:
                report.error(
                    "MAPPING-MISSING-NOTES",
                    f"a '{relationship}' mapping must explain the scope "
                    "difference in the notes column",
                    relative,
                    line_number,
                )
            if standard.startswith("OWASP Application Security") and external_id:
                if version and version != ASVS_VERSION:
                    report.error(
                        "MAPPING-ASVS-VERSION",
                        f"ASVS mapping row names version {version}, but the "
                        f"vendored requirement list is version {ASVS_VERSION}",
                        relative,
                        line_number,
                    )
                if (
                    asvs_requirements is not None
                    and external_id not in asvs_requirements
                ):
                    report.error(
                        "MAPPING-UNKNOWN-ASVS-REQUIREMENT",
                        f"ASVS requirement '{external_id}' does not exist in "
                        f"ASVS {ASVS_VERSION}",
                        relative,
                        line_number,
                    )

            key = (internal, standard, external_id)
            if key in seen:
                report.error(
                    "MAPPING-DUPLICATE-ROW",
                    f"duplicate mapping row for '{internal}' to '{standard}' '{external_id}'",
                    relative,
                    line_number,
                )
            seen.add(key)


# --------------------------------------------------------------------------- #
# Check: markdown hygiene
# --------------------------------------------------------------------------- #


#: A line that consists only of a URL, bare or as an autolink.
#:
#: A URL is an atomic token. It cannot be wrapped without breaking it, so a
#: line that carries nothing but a URL is exempt from the line-length rule in
#: the same way that a table row and a fenced code block are.
_URL_ONLY_LINE_RE = re.compile(r'^\s*<?https?://\S+>?\s*$')
_INLINE_CODE_SPAN_RE = re.compile(r"`+[^`]*`+")
# The URL body may not contain ``<``: uncapped, repeated ``<https://a``
# fragments make every start position scan to end-of-line (quadratic).
_MALFORMED_AUTOLINK_RE = re.compile(r"<(?P<url>https?://[^<>\s]+[;,.:])>")

#: Raw HTML that must never appear in published Markdown outside code:
#: script/iframe/object/embed elements, event-handler attributes inside
#: a tag, and ``javascript:`` URLs. MkDocs renders raw HTML verbatim, so
#: any of these is a stored-XSS vector on the published site.
_UNSAFE_RAW_HTML_RES = (
    re.compile(r"<\s*(?:script|iframe|object|embed)\b", re.IGNORECASE),
    re.compile(r"<[^<>]*\son[a-z]+\s*=", re.IGNORECASE),
    re.compile(r"javascript\s*:", re.IGNORECASE),
)


def check_markdown_hygiene(root: Path, documents: dict[str, Document], report: Report) -> None:
    """Check line length, trailing whitespace, tabs and placeholder text.

    The formatting rules apply to Markdown documents. CSV and YAML data files
    are exempt: their lines are machine-parsed and cannot be wrapped.
    """
    for relative, doc in sorted(documents.items()):
        if not relative.endswith(".md"):
            continue
        if doc.unterminated_fence:
            report.error(
                "UNTERMINATED-CODE-FENCE",
                "a fenced code block is never closed; everything after its "
                "opening fence is treated as code and is invisible to the "
                "structural checks",
                relative,
                hint="close the fence with a matching ``` line",
            )
        if not any(level == 1 for level, _text, _line in doc.headings):
            report.error(
                "MISSING-H1",
                "document has no level-one heading",
                relative,
                hint="start the document with a single '# Title' heading",
            )
        prose = _prose_lines(doc)
        code_mask = _code_mask(doc)
        for index, line in enumerate(doc.lines):
            number = index + 1
            # Tabs and trailing whitespace inside fenced code are sample
            # content, not formatting defects.
            if not code_mask[index]:
                if line.rstrip("\n") != line.rstrip():
                    report.warning(
                        "MD-TRAILING-WHITESPACE",
                        "line has trailing whitespace",
                        relative,
                        number,
                    )
                if "\t" in line:
                    report.warning(
                        "MD-TAB",
                        "line contains a tab character; use spaces for indentation",
                        relative,
                        number,
                    )
            stripped = prose[index]
            # Markdown table rows cannot be wrapped without breaking the table,
            # and a URL is an atomic token that cannot be split, so the
            # line-length rule applies to neither.
            if (
                stripped
                and len(stripped) > MAX_LINE_LENGTH
                and not stripped.lstrip().startswith("|")
                and not _URL_ONLY_LINE_RE.match(stripped)
            ):
                report.warning(
                    "MD-LONG-LINE",
                    f"line is {len(stripped)} characters; the limit is "
                    f"{MAX_LINE_LENGTH}",
                    relative,
                    number,
                )
            if stripped:
                # ``stripped`` is already code-blanked prose; the span
                # substitution only matters for a stray unmatched backtick.
                autolink_text = (
                    _INLINE_CODE_SPAN_RE.sub("", stripped) if "`" in stripped else stripped
                )
                for pattern in _UNSAFE_RAW_HTML_RES:
                    if pattern.search(stripped):
                        report.error(
                            "UNSAFE-RAW-HTML",
                            "raw HTML with script-capable content "
                            "(script/iframe/object/embed element, "
                            "event-handler attribute or javascript: URL) "
                            "is not permitted in published Markdown; "
                            "show it inside a code span or fence if it "
                            "is an example",
                            relative,
                            number,
                        )
                        break
                for match in _MALFORMED_AUTOLINK_RE.finditer(autolink_text):
                    report.error(
                        "MALFORMED-AUTOLINK",
                        f"malformed autolink includes trailing punctuation: <{match.group('url')}>",
                        relative,
                        number,
                        hint="move trailing punctuation outside the closing '>'",
                    )

        _check_placeholders(doc, prose, report)


def _strip_markdown_links(text: str) -> str:
    """Remove inline links, images and reference links from ``text``.

    Placeholder detection must not treat link text as a template slot.
    """
    text = INLINE_LINK_RE.sub(r"\g<text>", text)
    # Reference-style links: [text][label] and collapsed [label][].
    # Label lengths capped for the same quadratic-input reason as
    # REF_LINK_USE_RE.
    text = re.sub(r"\[([^\]\n]{0,100})\]\[[^\]\n]{0,100}\]", r"\1", text)
    text = REF_LINK_DEF_RE.sub("", text)
    return text


#: Precompiled whole-word patterns for alphabetic placeholder tokens,
#: built once instead of per line (the per-line ``re.escape`` + compile
#: was the validator's single largest cost).
_PLACEHOLDER_WORD_RES = {
    token: re.compile(r"(?<![A-Za-z])" + re.escape(token) + r"(?![A-Za-z])", re.IGNORECASE)
    for token in PLACEHOLDER_TOKENS
    if re.fullmatch(r"[A-Za-z]+", token)
}


def _check_placeholders(doc: Document, prose: list[str], report: Report) -> None:
    """Report unresolved template slots and editorial markers."""
    if doc.rel_path.startswith("templates/"):
        # Templates intentionally contain unresolved slots.
        return

    reference_labels = {label.lower() for label in doc.reference_links}

    for index, line in enumerate(prose):
        if not line.strip():
            continue
        number = index + 1
        # ``prose`` lines already have inline code blanked (see
        # _markdown_text_only), so a bracketed example or the word TODO
        # inside backticks never reaches this scan.
        without_code = line
        stripped = (
            _strip_markdown_links(without_code) if "[" in without_code else without_code
        )

        for match in BRACKET_SLOT_RE.finditer(stripped):
            slot = match.group("slot").strip()
            if slot in ALLOWED_BRACKET_SLOTS:
                continue
            if slot == "Unreleased" or re.fullmatch(
                r"v?\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?", slot
            ):
                # Keep-a-Changelog release headings (``## [0.10.0-draft]``),
                # not unresolved template slots.
                continue
            if CONTROL_ID_RE.match(slot):
                continue
            if slot.lower() in reference_labels:
                # A reference-style link label, not a template slot.
                continue
            if slot.startswith(("http://", "https://")):
                continue
            report.error(
                "PLACEHOLDER-SLOT",
                f"unresolved template slot found: [{slot}]",
                doc.rel_path,
                number,
                hint="published content must not contain template slots",
            )

        lowered = without_code.lower()
        for token in PLACEHOLDER_TOKENS:
            if token.lower() not in lowered:
                continue
            if re.fullmatch(r"[A-Za-z]+", token):
                # Whole-word match: ``TODOS`` or ``METHODOLOGY`` must not
                # trip a search for the bare token ``TODO``/``TBD``.
                found = _PLACEHOLDER_WORD_RES[token].search(without_code)
            else:
                found = True
            if found:
                report.error(
                    "PLACEHOLDER-TEXT",
                    f"unresolved placeholder token found: '{token}'",
                    doc.rel_path,
                    number,
                    hint="published content must not contain placeholders",
                )


# --------------------------------------------------------------------------- #
# Check: publishable web files under docs/
# --------------------------------------------------------------------------- #


def check_publishable_web_files(root: Path, report: Report) -> None:
    """Reject HTML/JS files under ``docs/`` outside ``docs/assets/``.

    MkDocs copies non-Markdown files under ``docs/`` verbatim into the
    published site, but the document scan only parses Markdown/CSV/YAML:
    an ``.html`` or ``.js`` file dropped into a domain directory would
    be published completely unchecked (script included). Static assets
    belong in ``docs/assets/``, where stylesheets already live.
    """
    docs_dir = root / "docs"
    if not docs_dir.is_dir():
        return
    for path in sorted(docs_dir.rglob("*")):
        if not path.is_file() and not path.is_symlink():
            continue
        if path.suffix.lower() not in (".html", ".htm", ".js", ".mjs"):
            continue
        relative = _rel(root, path)
        if relative.startswith("docs/assets/"):
            continue
        if any(part in EXCLUDED_DIR_NAMES for part in path.relative_to(root).parts):
            continue
        report.error(
            "PUBLISHABLE-WEB-FILE",
            f"publishable web file '{relative}' sits under docs/ outside "
            "docs/assets/; MkDocs would copy it to the site unchecked",
            relative,
            hint="move static assets to docs/assets/ or remove the file",
        )


# --------------------------------------------------------------------------- #
# Check: empty documents
# --------------------------------------------------------------------------- #


def check_empty_documents(documents: dict[str, Document], report: Report) -> None:
    """Report Markdown documents with no content at all.

    A stub file otherwise passes silently: it defines no controls, matches
    no checklist structure, and at most earns an orphan warning.
    """
    for relative, doc in sorted(documents.items()):
        if not relative.endswith(".md"):
            continue
        if not "\n".join(doc.lines).strip():
            report.error(
                "EMPTY-DOCUMENT",
                "document is empty; write its content or remove the file",
                relative,
            )


# --------------------------------------------------------------------------- #
# Check: filenames
# --------------------------------------------------------------------------- #


def check_filenames(root: Path, report: Report) -> None:
    """Verify that document filenames follow the repository naming convention."""
    for directory in ("docs", "templates"):
        base = root / directory
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in (".md", ".csv", ".yaml", ".yml"):
                continue
            name = path.name
            if name in ("README.md", "index.md"):
                continue
            if BAD_FILENAME_RE.search(name):
                report.error(
                    "BAD-FILENAME",
                    f"filename '{name}' contains characters outside "
                    "[a-z0-9._-]",
                    _rel(root, path),
                    hint="use lowercase with hyphens",
                )
            if name != name.lower():
                report.error(
                    "BAD-FILENAME-CASE",
                    f"filename '{name}' is not lowercase",
                    _rel(root, path),
                )
            # Directory components are served as part of the site URL, so
            # they follow the same convention as the filenames inside them.
            for part in path.relative_to(base).parts[:-1]:
                if BAD_FILENAME_RE.search(part) or part != part.lower():
                    report.error(
                        "BAD-FILENAME",
                        f"directory '{part}' in '{_rel(root, path)}' violates "
                        "the naming convention ([a-z0-9._-], lowercase)",
                        _rel(root, path),
                        hint="use lowercase with hyphens",
                    )
                    break


# --------------------------------------------------------------------------- #
# Check: orphaned documents
# --------------------------------------------------------------------------- #


def check_orphaned_documents(
    root: Path, documents: dict[str, Document], report: Report
) -> None:
    """Report documents that are not referenced from any other document."""
    linked: set[str] = set()
    for relative, doc in documents.items():
        targets = [target for target, _line in doc.links]
        # Only *used* reference definitions count as links: an unused
        # definition must not rescue its target from orphanhood.
        used_labels = {label for label, _line in doc.reference_usages}
        targets.extend(
            target
            for label, target in doc.reference_links.items()
            if label in used_labels
        )
        for target in targets:
            if _is_external(target):
                continue
            resolved = _resolve_link(root, doc.path, target)
            if resolved is None:
                continue
            resolved_rel = _rel_any(root, resolved)
            if resolved_rel != relative:
                linked.add(resolved_rel)

    for relative in sorted(documents):
        # Root documents are entry points (README, AGENTS, licence
        # index, ...), not site pages that need an inbound link.
        if relative in ROOT_DOCUMENTS:
            continue
        if relative.endswith("/index.md"):
            continue
        if relative.startswith("docs/00-overview/"):
            continue
        if relative.startswith("docs/references/vendor/"):
            continue
        if relative.startswith("templates/"):
            continue
        if relative not in linked:
            # Promoted from warning: the corpus is clean under
            # --strict, so an unlinked document is simply unreachable.
            report.error(
                "ORPHAN-DOCUMENT",
                "document is not linked from any other document",
                relative,
                hint="link it from the relevant domain index or overview page",
            )
