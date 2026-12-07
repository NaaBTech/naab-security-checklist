"""The individual validation checks performed by the NaaB validator.

Licensed under the Apache License, Version 2.0.

Each check is a function that takes the parsed documents and registries and
records findings on a :class:`~naabcheck.model.Report`. Severity semantics:

* **error** — the repository is invalid; the validator exits non-zero.
* **warning** — a quality or hygiene issue; reported but does not fail the run
  unless ``--strict`` is supplied.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote, urlparse

from .model import (
    ALLOWED_ASSESSMENT_STATUSES,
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
    BAD_FILENAME_RE,
    BRACKET_SLOT_RE,
    CHECKLIST_ID_RE,
    CHECKLIST_METADATA_KEYS,
    CHECKLIST_SECTIONS,
    CHECKLIST_STATUS_REVIEW_STATES,
    CONTROL_ID_RE,
    CONTROL_ID_TOKEN_RE,
    DOMAIN_CODES,
    INLINE_LINK_RE,
    MAX_LINE_LENGTH,
    PLACEHOLDER_TOKENS,
    REF_LINK_DEF_RE,
    REQUIRED_CONTROL_FIELD_KEYS,
    REVIEW_STATE_CONTROL_STATUS,
    SECURITY_DOMAINS,
    Control,
    Document,
    Report,
)
from .parser import github_anchor, match_fence_open
from .registry import ControlRecord, SourceRecord, read_csv_rows, registered_urls

# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #


def _rel(root: Path, path: Path) -> str:
    """Return a POSIX-style path relative to the repository root."""
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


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


def _markdown_text_only(lines: list[str]) -> list[str]:
    """Return the document with fenced code block content blanked out."""
    mask = _strip_code_segments(lines)
    return [
        "" if mask[index] and not line.strip().startswith("```") and not line.strip().startswith("~~~")
        else line
        for index, line in enumerate(lines)
    ]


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
            continue

        text = "\n".join(doc.lines)
        if len(text.strip()) < 400:
            report.error(
                "DOMAIN-THIN-INDEX",
                "domain index is too short to be useful; it must describe scope, "
                "planned checklist topics, relevant standards and development status",
                relative,
                hint="see docs/00-overview/ for the expected structure of a domain index",
            )

        for heading in ("## Scope", "## Planned Checklists", "## Relevant Standards"):
            if heading not in text:
                report.error(
                    "DOMAIN-INDEX-SECTION",
                    f"domain index is missing the required section '{heading}'",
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
    for relative, doc in sorted(documents.items()):
        if doc.is_checklist:
            _check_checklist_sections(doc, report)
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
        summary_block = "\n".join(doc.lines[start_line:end_line])
        controls_by_id = {control.control_id: control for control in doc.controls}
        for control in doc.controls:
            if control.control_id not in summary_block:
                report.error(
                    "CHECKLIST-SUMMARY-MISSING-CONTROL",
                    f"checklist assessment summary is missing control '{control.control_id}'",
                    relative,
                    control.line,
                )

        for offset, line in enumerate(doc.lines[start_line:end_line]):
            stripped = line.strip()
            if not stripped.startswith("|"):
                continue
            raw_cells = re.split(r"(?<!\\)\|", stripped.strip("|"))
            cells = [cell.replace(r"\|", "|").strip() for cell in raw_cells]
            if not cells:
                continue
            first_cell = cells[0].strip("`").strip()
            if not CONTROL_ID_RE.fullmatch(first_cell):
                continue
            line_no = start_line + offset + 1
            control = controls_by_id.get(first_cell)
            if control is None:
                report.error(
                    "CHECKLIST-SUMMARY-UNKNOWN-CONTROL",
                    f"checklist assessment summary references undefined control '{first_cell}'",
                    relative,
                    line_no,
                )
                continue
            if len(cells) >= 2 and cells[1] != control.title:
                report.error(
                    "CHECKLIST-SUMMARY-TITLE-MISMATCH",
                    f"assessment summary title for '{first_cell}' does not match control heading",
                    relative,
                    line_no,
                )
            if len(cells) >= 3:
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
            if len(cells) >= 4:
                status_cell = cells[3].strip("`").strip()
                if status_cell and status_cell not in ALLOWED_ASSESSMENT_STATUSES:
                    report.error(
                        "INVALID-STATUS-VALUE",
                        f"invalid assessment status '{status_cell}'",
                        relative,
                        line_no,
                        hint="allowed values: " + ", ".join(ALLOWED_ASSESSMENT_STATUSES),
                    )


def _check_control_fields(doc: Document, control: Control, report: Report) -> None:
    """Verify that a single control defines all eleven required fields."""
    present = {field.key for field in control.fields}

    for key, canonical in zip(REQUIRED_CONTROL_FIELD_KEYS, _canonical_fields()):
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
        body = "\n".join([procedure.value] + procedure.continuation_lines)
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
        body = "\n".join([references.value] + references.continuation_lines)
        if "https://" not in body:
            report.error(
                "CONTROL-MISSING-REFERENCE-URL",
                f"control {control.control_id} does not cite a source with an HTTPS URL",
                doc.rel_path,
                references.line,
            )
        if "http://" in body:
            report.error(
                "CONTROL-INSECURE-REFERENCE-URL",
                f"control {control.control_id} cites an insecure 'http://' URL; use 'https://'",
                doc.rel_path,
                references.line,
            )


def _canonical_fields() -> tuple[str, ...]:
    """Return the canonical control field names in canonical order."""
    from .model import REQUIRED_CONTROL_FIELDS

    return REQUIRED_CONTROL_FIELDS


# --------------------------------------------------------------------------- #
# Check: assessment status values
# --------------------------------------------------------------------------- #


def check_assessment_statuses(documents: dict[str, Document], report: Report) -> None:
    """Validate the status values used in assessment summary tables."""
    status_pattern = re.compile(r"`(?P<status>[A-Z][A-Z0-9/-]*)`")

    for relative, doc in sorted(documents.items()):
        for index, line in enumerate(doc.lines):
            if not line.strip().startswith("|"):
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
    for relative, doc in sorted(documents.items()):
        review_state = doc.metadata.get("Review State")
        derived = (
            REVIEW_STATE_CONTROL_STATUS.get(review_state.value.strip())
            if review_state
            else None
        )
        for control in doc.controls:
            if derived is not None:
                expected_status[control.control_id] = derived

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

        expected = expected_status.get(control_id)
        if expected is not None and record.status != expected:
            report.error(
                "REGISTRY-STATUS-MISMATCH",
                f"control '{control_id}' is registered as '{record.status}' but "
                f"the checklist that defines it is at a review state that "
                f"implies '{expected}'",
                "references/control-registry.csv",
                hint="run 'py -3 scripts/build-registry.py --update' to "
                "synchronise the registry with the documents",
            )

    # Every registry entry must correspond to a defined control, or be an
    # explicit reservation or retirement.
    defined_ids = set(definitions)
    for control_id, record in sorted(control_registry.items()):
        if record.status not in ALLOWED_CONTROL_STATUSES:
            report.error(
                "REGISTRY-INVALID-STATUS",
                f"control '{control_id}' has invalid registry status "
                f"'{record.status}'",
                "references/control-registry.csv",
                hint="allowed values: " + ", ".join(ALLOWED_CONTROL_STATUSES),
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
    """
    known = set(control_registry)
    for relative, doc in sorted(documents.items()):
        if not relative.endswith(".md"):
            continue
        prose = _markdown_text_only(doc.lines)
        for index, line in enumerate(prose):
            for match in CONTROL_ID_TOKEN_RE.finditer(line):
                control_id = match.group(1)
                if control_id.split("-")[0] not in DOMAIN_CODES:
                    continue
                if control_id in known:
                    continue
                report.error(
                    "UNKNOWN-CONTROL-REFERENCE",
                    f"reference to undefined control identifier '{control_id}'",
                    relative,
                    index + 1,
                    hint=(
                        "define the control in a checklist and append it to "
                        "references/control-registry.csv"
                    ),
                )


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
    if _is_external(target):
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
            target_doc = documents.get(_rel(root, resolved))
            if target_doc is not None:
                if anchor.group("anchor").lower() not in target_doc.anchors():
                    report.warning(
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


def _is_external(target: str) -> bool:
    """True when a link target points outside the repository."""
    if target.startswith(("http://", "https://", "mailto:", "tel:", "ftp://", "//")):
        return True
    parsed = urlparse(target)
    return bool(parsed.scheme)


def _resolve_link(root: Path, source: Path, target: str) -> Path | None:
    """Resolve a relative link target to an existing path, or ``None``.

    A link to a directory resolves to the directory itself: GitHub renders a
    directory listing, and the repository has no ``index.md`` in every
    directory.
    """
    path_part = unquote(target.split("#", 1)[0])
    if not path_part:
        return source
    if path_part.startswith("/"):
        candidate = root / path_part.lstrip("/")
    else:
        candidate = (source.parent / path_part).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError:
        return None
    if candidate.is_dir():
        return candidate
    if candidate.exists():
        return candidate
    return None


# --------------------------------------------------------------------------- #
# Check: source registry coverage
# --------------------------------------------------------------------------- #


def check_source_registry(
    documents: dict[str, Document],
    sources: list[SourceRecord],
    report: Report,
) -> None:
    """Verify registry integrity and that external links are registered."""
    seen_ids: set[str] = set()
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
        if not source.canonical_url:
            report.error(
                "SOURCE-REGISTRY-NO-URL",
                f"source '{source.source_id}' has no canonical URL",
                "references/source-registry.csv",
            )
        if not source.verification_date:
            report.error(
                "SOURCE-REGISTRY-NO-VERIFICATION-DATE",
                f"source '{source.source_id}' has no verification date",
                "references/source-registry.csv",
                hint="every source must record when it was last verified",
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
            if target.startswith(("http://", "https://")):
                candidates.append((target, line))
        for _label, target in sorted(doc.reference_links.items()):
            if target.startswith(("http://", "https://")):
                candidates.append((target, None))

        seen_url_lines: set[tuple[str, int | None]] = set()
        for url, line in candidates:
            if (url, line) in seen_url_lines:
                continue
            seen_url_lines.add((url, line))
            normalised = url.rstrip("/")
            if normalised in known_urls:
                continue
            if _url_is_registered_under_root(normalised, known_urls):
                continue
            report.warning(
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
    actual = target.read_text(encoding="utf-8")
    if actual != expected:
        report.warning(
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
    """Verify that every ASVS citation names a real requirement."""
    if not asvs_requirements:
        report.error(
            "ASVS-EXPORT-MISSING",
            "the vendored ASVS requirement list could not be loaded; ASVS "
            "citations cannot be verified",
            "references/vendor/asvs-5.0.0-requirements.csv",
            hint=(
                "see references/vendor/README.md for the update procedure"
            ),
        )
        return

    for relative, doc in sorted(documents.items()):
        prose = _markdown_text_only(doc.lines)
        for index, line in enumerate(prose):
            for match in ASVS_CITATION_RE.finditer(line):
                version = match.group("version")
                requirement = match.group("req")
                if version != "5.0.0":
                    report.error(
                        "ASVS-UNKNOWN-VERSION",
                        f"ASVS citation uses version {version}, but the "
                        "vendored requirement list is version 5.0.0",
                        relative,
                        index + 1,
                    )
                    continue
                if requirement not in asvs_requirements:
                    report.error(
                        "ASVS-UNKNOWN-REQUIREMENT",
                        f"ASVS requirement '{requirement}' does not exist in "
                        "ASVS 5.0.0",
                        relative,
                        index + 1,
                        hint=(
                            "check the requirement identifier against "
                            "references/vendor/asvs-5.0.0-requirements.csv"
                        ),
                    )


# --------------------------------------------------------------------------- #
# Check: mappings
# --------------------------------------------------------------------------- #


def check_mappings(
    root: Path,
    documents: dict[str, Document],
    control_registry: dict[str, ControlRecord],
    asvs_requirements: dict[str, str],
    report: Report,
) -> None:
    """Validate every mapping file in ``mappings/``."""
    expected_header = [
        "internal_control_id",
        "external_standard",
        "external_control_id",
        "external_version",
        "relationship",
        "notes",
    ]
    standard_names = {source.name for source in _load_sources(root)}

    mapping_dir = (
        root / "docs" / "mappings"
        if (root / "docs" / "mappings").exists()
        else (root / "mappings")
    )
    for path in sorted(mapping_dir.glob("*.csv")):
        relative = _rel(root, path)
        try:
            rows = read_csv_rows(path)
        except (FileNotFoundError, ValueError) as error:
            report.error(
                "MAPPING-UNREADABLE",
                f"cannot read mapping file: {error}",
                relative,
            )
            continue

        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            import csv

            reader = csv.reader(handle)
            header = next(reader, [])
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
            line_number = index + 2
            internal = row.get("internal_control_id", "")
            standard = row.get("external_standard", "")
            external_id = row.get("external_control_id", "")
            version = row.get("external_version", "")
            relationship = row.get("relationship", "")
            notes = row.get("notes", "")

            if internal not in control_registry:
                report.error(
                    "MAPPING-UNKNOWN-CONTROL",
                    f"mapping references unknown internal control '{internal}'",
                    relative,
                    line_number,
                )
            if standard not in standard_names:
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
                if external_id not in asvs_requirements:
                    report.error(
                        "MAPPING-UNKNOWN-ASVS-REQUIREMENT",
                        f"ASVS requirement '{external_id}' does not exist in "
                        "ASVS 5.0.0",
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


def _load_sources(root: Path) -> list[SourceRecord]:
    """Load the source registry, tolerating a missing file."""
    from .registry import load_source_registry

    try:
        return load_source_registry(root)
    except (FileNotFoundError, ValueError):
        return []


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
_MALFORMED_AUTOLINK_RE = re.compile(r"<(?P<url>https?://[^>\s]+[;,.:])>")


def check_markdown_hygiene(root: Path, documents: dict[str, Document], report: Report) -> None:
    """Check line length, trailing whitespace, tabs and placeholder text.

    The formatting rules apply to Markdown documents. CSV and YAML data files
    are exempt: their lines are machine-parsed and cannot be wrapped.
    """
    for relative, doc in sorted(documents.items()):
        if not relative.endswith(".md"):
            continue
        prose = _markdown_text_only(doc.lines)
        for index, line in enumerate(doc.lines):
            number = index + 1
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
                for match in _MALFORMED_AUTOLINK_RE.finditer(
                    _INLINE_CODE_SPAN_RE.sub("", stripped)
                ):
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
    text = re.sub(r"\[([^\]\n]*)\]\[[^\]\n]*\]", r"\1", text)
    text = REF_LINK_DEF_RE.sub("", text)
    return text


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
        stripped = _strip_markdown_links(line)

        for match in BRACKET_SLOT_RE.finditer(stripped):
            slot = match.group("slot").strip()
            if slot in ALLOWED_BRACKET_SLOTS:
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

        lowered = line.lower()
        for token in PLACEHOLDER_TOKENS:
            if token.lower() in lowered:
                report.error(
                    "PLACEHOLDER-TEXT",
                    f"unresolved placeholder token found: '{token}'",
                    doc.rel_path,
                    number,
                    hint="published content must not contain placeholders",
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
        targets.extend(doc.reference_links.values())
        for target in targets:
            if _is_external(target):
                continue
            resolved = _resolve_link(root, doc.path, target)
            if resolved is None:
                continue
            resolved_rel = _rel(root, resolved)
            if resolved_rel != relative:
                linked.add(resolved_rel)

    for relative in sorted(documents):
        if relative in ("README.md", "CHANGELOG.md"):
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
            report.warning(
                "ORPHAN-DOCUMENT",
                "document is not linked from any other document",
                relative,
                hint="link it from the relevant domain index or overview page",
            )
