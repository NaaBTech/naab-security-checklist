"""Markdown parsing for the NaaB Security Checklist validator.

Licensed under the Apache License, Version 2.0.

The parser is deliberately structural rather than purely regex-based. It walks the
document line by line, tracks fenced code blocks so that ``#`` inside a shell
snippet is never mistaken for a heading, and extracts:

* the heading tree, with line numbers;
* control definitions (level-three headings whose text starts with a control id);
* ``- **Field:** value`` bullets together with their continuation lines;
* inline links, reference-style link definitions and bare URLs.

When ``markdown-it-py`` is installed it is used to cross-check the extracted link
set, but the results reported to the user always come from this parser so that
behaviour is identical on a clean checkout and in CI.
"""

from __future__ import annotations

import re
from pathlib import Path

from .model import (
    BARE_URL_RE,
    CHECKLIST_ID_RE,
    CONTROL_HEADING_RE,
    Control,
    Document,
    Field,
    FIELD_BULLET_RE,
    INLINE_LINK_RE,
    METADATA_BULLET_RE,
    REF_LINK_DEF_RE,
)

#: Opening fence for a fenced code block, e.g. `````bash`` (may be indented inside list items).
FENCE_RE = re.compile(r"^[ ]*(?P<fence>`{3,}|~{3,})(?P<info>.*)$")


def match_fence_open(line: str) -> str | None:
    """Return the fence delimiter when ``line`` opens a fenced code block.

    Supports indented code fences nested inside list items. Backtick info
    strings containing backticks are excluded per CommonMark rules so inline
    triple-backtick spans on a single line are not mistaken for block fences.
    """
    match = FENCE_RE.match(line)
    if not match:
        return None
    fence = match.group("fence")
    info = match.group("info")
    if fence[0] == "`" and "`" in info:
        return None
    return fence

#: An ATX heading, e.g. ``## 1. Purpose``.
ATX_HEADING_RE = re.compile(r"^\s{0,3}(?P<hashes>#{1,6})\s+(?P<text>.+?)\s*#*\s*$")

#: A setext heading underline.
SETEXT_RE = re.compile(r"^\s{0,3}(?P<underline>=+|-+)\s*$")

#: Characters GitHub strips when building a heading anchor.
_ANCHOR_STRIP_RE = re.compile(r"[^\w\- ]", re.UNICODE)


def strip_inline_code(text: str) -> str:
    """Remove inline code spans from ``text``.

    Heading anchors are computed from the plain heading text, so a code span
    inside a heading contributes its literal characters without backticks.
    """
    return re.sub(r"`+([^`]*)`+", r"\1", text)


def github_anchor(text: str, seen: set[str] | None = None) -> str:
    """Return the GitHub-style anchor for a heading.

    GitHub lowercases the heading, removes punctuation other than hyphens and
    underscores, replaces spaces with hyphens, and disambiguates repeated
    anchors by appending ``-1``, ``-2`` and so on.
    """
    plain = strip_inline_code(text).strip().lower()
    plain = _ANCHOR_STRIP_RE.sub("", plain)
    plain = plain.replace(" ", "-")
    if seen is None:
        return plain
    anchor = plain
    counter = 1
    while anchor in seen:
        anchor = f"{plain}-{counter}"
        counter += 1
    seen.add(anchor)
    return anchor


def _is_fence_end(line: str, fence: str) -> bool:
    """True when ``line`` closes an open fenced code block."""
    stripped = line.strip()
    return stripped.startswith(fence[0] * len(fence)) and set(stripped) == {fence[0]}


def _iter_code_and_text(lines: list[str]):
    """Yield ``(index, line, in_code_block)`` for every line of a document."""
    fence: str | None = None
    for index, line in enumerate(lines):
        if fence is None:
            opened = match_fence_open(line)
            if opened is not None:
                fence = opened
                yield index, line, True
                continue
            yield index, line, False
        else:
            in_code = not _is_fence_end(line, fence)
            if not in_code:
                fence = None
            yield index, line, True


def parse_document(path: Path, rel_path: str, text: str) -> Document:
    """Parse ``text`` into a :class:`~naabcheck.model.Document`."""
    lines = text.splitlines()
    doc = Document(path=path, rel_path=rel_path, lines=lines)

    _parse_headings(doc, lines)
    _parse_links(doc, lines)
    _parse_metadata_and_controls(doc, lines)
    return doc


def _parse_headings(doc: Document, lines: list[str]) -> None:
    """Populate ``doc.headings`` with ``(level, text, line_number)`` tuples."""
    fence: str | None = None
    previous_index: int | None = None

    for index, line in enumerate(lines):
        if fence is not None:
            if _is_fence_end(line, fence):
                fence = None
            continue

        opened = match_fence_open(line)
        if opened is not None:
            fence = opened
            previous_index = None
            continue

        heading_match = ATX_HEADING_RE.match(line)
        if heading_match:
            level = len(heading_match.group("hashes"))
            text = heading_match.group("text").strip()
            doc.headings.append((level, text, index + 1))
            previous_index = index
            continue

        # Setext heading: the previous non-empty line is the heading text.
        if previous_index is not None and SETEXT_RE.match(line):
            underline = line.strip()
            level = 1 if underline.startswith("=") else 2
            candidate = lines[previous_index].strip()
            if candidate:
                doc.headings.append((level, candidate, previous_index + 1))
            previous_index = None
            continue

        if not line.strip():
            previous_index = None
        elif previous_index is not None and line.startswith("  ") and not line.startswith("   "):
            # An indented continuation of a potential setext heading.
            continue
        else:
            previous_index = index


def _parse_links(doc: Document, lines: list[str]) -> None:
    """Extract inline links, reference definitions and bare URLs."""
    in_code = False
    fence: str | None = None

    for index, line in enumerate(lines):
        if fence is None:
            opened = match_fence_open(line)
            if opened is not None:
                fence = opened
                in_code = True
                continue
        else:
            if _is_fence_end(line, fence):
                fence = None
                in_code = False
                continue
            in_code = True

        if in_code:
            continue

        definition = REF_LINK_DEF_RE.match(line)
        if definition:
            doc.reference_links[definition.group("label").strip().lower()] = (
                definition.group("target").strip()
            )

        stripped = strip_inline_code(line)
        for match in INLINE_LINK_RE.finditer(stripped):
            doc.links.append((match.group("target"), index + 1))

        for match in BARE_URL_RE.finditer(stripped):
            doc.bare_urls.append((match.group(0).rstrip(".,;:"), index + 1))


def _collect_field_bullets(lines: list[str], start: int, end: int) -> list[Field]:
    """Collect ``- **Name:** value`` bullets from ``lines[start:end]``.

    Continuation lines (indented content and list items that are not themselves
    field bullets) are attached to the preceding field.
    """
    fields: list[Field] = []
    current: Field | None = None
    fence: str | None = None

    for index in range(start, end):
        raw = lines[index]
        if fence is not None:
            if _is_fence_end(raw, fence):
                fence = None
            if current is not None:
                current.continuation_lines.append(raw)
            continue

        opened = match_fence_open(raw)
        if opened is not None:
            fence = opened
            if current is not None:
                current.continuation_lines.append(raw)
            continue

        if not raw.strip():
            if current is not None:
                current.continuation_lines.append("")
            continue

        bullet = FIELD_BULLET_RE.match(raw)
        is_top_level_bullet = bool(re.match(r"^\s{0,3}[-*]\s+", raw))

        if bullet and not raw.startswith("    "):
            current = Field(
                name=bullet.group("name").strip(),
                value=bullet.group("value").strip(),
                line=index + 1,
            )
            fields.append(current)
            continue

        if current is None:
            continue

        # A new top-level bullet that is not a field starts a fresh list; it is
        # not part of the previous field's value.
        if is_top_level_bullet:
            current = None
            continue

        current.continuation_lines.append(raw)

    return fields


def _parse_metadata_and_controls(doc: Document, lines: list[str]) -> None:
    """Populate metadata, controls and the checklist flag."""
    heading_positions = [
        (level, text, line) for level, text, line in doc.headings if level in (2, 3)
    ]

    for position, (level, text, line) in enumerate(heading_positions):
        start = line  # 1-based line of the heading; slice is 0-based
        end = (
            heading_positions[position + 1][2] - 1
            if position + 1 < len(heading_positions)
            else len(lines)
        )

        if level == 2 and text == "Metadata":
            for item in _collect_field_bullets(lines, start, end):
                doc.metadata[item.name] = item
            continue

        if level == 3:
            match = CONTROL_HEADING_RE.match(text)
            if not match:
                continue
            doc.controls.append(
                Control(
                    control_id=match.group("id"),
                    title=match.group("title").strip(),
                    line=line,
                    file=doc.path,
                    fields=_collect_field_bullets(lines, start, end),
                )
            )

    checklist_id = doc.metadata.get("Checklist ID")
    if checklist_id:
        value = checklist_id.value.strip()
        doc.is_checklist = bool(CHECKLIST_ID_RE.match(value))


def collect_control_ids(doc: Document) -> list[tuple[str, int]]:
    """Return ``(control_id, line)`` for every control defined in ``doc``."""
    return [(control.control_id, control.line) for control in doc.controls]
