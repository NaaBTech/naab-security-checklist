# SPDX-License-Identifier: Apache-2.0
"""Markdown parsing for the NaaB Security Checklist validator.

Licensed under the Apache License, Version 2.0.

The parser is deliberately structural rather than purely regex-based. It walks the
document line by line, tracks fenced code blocks so that ``#`` inside a shell
snippet is never mistaken for a heading, and extracts:

* the heading tree, with line numbers;
* control definitions (level-three headings whose text starts with a control id);
* ``- **Field:** value`` bullets together with their continuation lines;
* inline links, reference-style link definitions and bare URLs.

The parser is self-contained (standard library only), so validation results
are identical on a clean checkout and in CI.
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
    HTML_LINK_RE,
    INLINE_LINK_RE,
    REF_LINK_DEF_RE,
    REF_LINK_USE_RE,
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
    The closing backtick run must match the opening run length.
    """
    return re.sub(r"(`+)(.+?)\1", r"\2", text)


def _heading_plain_text(text: str) -> str:
    """Return the rendered text content of a heading.

    Both GitHub and MkDocs slugify the *rendered* heading text, not the
    raw Markdown source: links contribute their link text, images their
    alt text, HTML tags their inner text, entities are decoded, and
    emphasis markers disappear. Slugifying raw source instead leaks
    artefacts such as ``guideguidemd`` or ``foo-spanbarspan``.
    """
    import html

    plain = strip_inline_code(text)
    plain = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\[([^\]]*)\]\[[^\]]*\]", r"\1", plain)
    plain = re.sub(r"<[^>]+>", "", plain)
    plain = html.unescape(plain)
    plain = re.sub(r"(\*\*|__)(.+?)\1", r"\2", plain)
    plain = re.sub(r"~~(.+?)~~", r"\1", plain)
    plain = re.sub(r"(?<![\w])\*([^\*]+)\*(?![\w])", r"\1", plain)
    plain = re.sub(r"(?<![\w])_([^_]+)_(?![\w])", r"\1", plain)
    return plain


def blank_inline_code(text: str) -> str:
    """Replace every inline code span with same-length spaces.

    Link, URL, control-reference and ASVS scanning must not see the
    *contents* of a code span: `` `[x](missing.md)` `` in prose that
    merely demonstrates Markdown syntax is not a link to ``missing.md``.
    Blanking (rather than deleting) preserves column positions.
    """
    # The closing run must match the opening run length: a
    # double-backtick span containing a single backtick would otherwise
    # terminate at the inner backtick and leak its tail into the scan.
    return re.sub(
        r"(`+)(?:.+?)\1", lambda match: " " * len(match.group(0)), text
    )


def github_anchor(text: str, seen: set[str] | None = None) -> str:
    """Return the GitHub-style anchor for a heading.

    GitHub lowercases the heading, removes punctuation other than hyphens and
    underscores, replaces spaces with hyphens, and disambiguates repeated
    anchors by appending ``-1``, ``-2`` and so on.
    """
    plain = _heading_plain_text(text).strip().lower()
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


def mkdocs_anchor(text: str, seen: set[str] | None = None) -> str:
    """Return the MkDocs/Python-Markdown anchor for a heading.

    Mirrors ``markdown.extensions.toc.slugify`` (separator ``-``,
    non-Unicode mode) plus its ``unique`` suffixing (``_1``, ``_2``, …):
    NFKD-fold to ASCII, drop non-word characters except whitespace and
    hyphens, strip/lowercase, then collapse runs of whitespace/hyphens
    to a single hyphen. This differs from :func:`github_anchor` wherever
    punctuation sits between spaces (``&``, ``·``, ``—``): GitHub keeps
    ``--`` there, Python-Markdown collapses to ``-``. A fragment copied
    from a GitHub preview can therefore resolve on GitHub yet silently
    fail on the published site; the validator warns about that case.
    """
    import unicodedata

    # attr_list: a trailing {#custom-id} sets the HTML id verbatim on the
    # published site (GitHub ignores the syntax and slugifies it literally).
    attr_match = re.search(r"\{#([A-Za-z0-9_-]+)(?:\s[^}]*)?\}\s*$", text)
    if attr_match:
        value = attr_match.group(1)
    else:
        value = unicodedata.normalize("NFKD", _heading_plain_text(text))
        value = value.encode("ascii", "ignore").decode("ascii")
        value = re.sub(r"[^\w\s-]", "", value).strip().lower()
        value = re.sub(r"[-\s]+", "-", value)
    if seen is None:
        return value
    # Mirror markdown.extensions.toc.unique: on collision (or empty slug)
    # strip an existing _N suffix and increment the base counter.
    if value in seen or not value:
        match = re.match(r"^(.*)_([0-9]+)$", value)
        if match:
            base, count = match.group(1), int(match.group(2))
        else:
            base, count = value, 0
        count += 1
        value = f"{base}_{count}"
        while value in seen:
            count += 1
            value = f"{base}_{count}"
    seen.add(value)
    return value


def _blank_line_stateful(line: str, open_run: int) -> tuple[str, int]:
    """Blank inline code in one line, carrying an unclosed span across lines.

    A CommonMark code span may open on one line and close on the next;
    per-line blanking would leak its contents into link/prose scans.
    ``open_run`` is the length of the backtick run that opened the span
    (0 when not inside one); the returned run continues the state.
    """
    out: list[str] = []
    index = 0
    length = len(line)
    while index < length:
        if open_run:
            match = None
            for candidate in re.finditer(r"`+", line[index:]):
                if len(candidate.group(0)) == open_run:
                    match = candidate
                    break
            if match is None:
                out.append(" " * (length - index))
                index = length
                break
            end = index + match.end()
            out.append(" " * (end - index))
            index = end
            open_run = 0
            continue
        match = re.search(r"`+", line[index:])
        if match is None:
            out.append(line[index:])
            break
        run_start = index + match.start()
        run_len = len(match.group(0))
        close_end = None
        for candidate in re.finditer(r"`+", line[run_start + run_len:]):
            if len(candidate.group(0)) == run_len:
                close_end = run_start + run_len + candidate.end()
                break
        out.append(line[index:run_start])
        if close_end is None:
            out.append(" " * (length - run_start))
            open_run = run_len
            index = length
        else:
            out.append(" " * (close_end - run_start))
            index = close_end
    return "".join(out), open_run


def blank_inline_code_lines(lines: list[str]) -> list[str]:
    """Blank inline code spans across a line sequence (spans may wrap)."""
    result: list[str] = []
    open_run = 0
    for line in lines:
        blanked, open_run = _blank_line_stateful(line, open_run)
        result.append(blanked)
    return result


def blank_html_comments_lines(lines: list[str]) -> list[str]:
    """Blank HTML comments (``<!-- ... -->``, possibly multiline) with spaces.

    Commented-out content is invisible when rendered, so headings, links,
    fields and prose scans must not see it — otherwise a fully commented
    checklist "passes" while publishing nothing, and a link existing only
    inside a comment rescues its target from orphan detection. Lengths and
    line numbers are preserved; fence delimiter lines reset the comment
    state (comment markers inside fenced code are literal text).
    """
    result: list[str] = []
    in_comment = False
    fence: str | None = None
    for line in lines:
        if fence is None:
            opened = match_fence_open(line)
            if opened is not None:
                fence = opened
                in_comment = False
                result.append(line)
                continue
        else:
            if _is_fence_end(line, fence):
                fence = None
            result.append(line)
            continue
        out: list[str] = []
        index = 0
        while index < len(line):
            if in_comment:
                end = line.find("-->", index)
                if end == -1:
                    out.append(" " * (len(line) - index))
                    index = len(line)
                else:
                    out.append(" " * (end + 3 - index))
                    index = end + 3
                    in_comment = False
            else:
                start = line.find("<!--", index)
                if start == -1:
                    out.append(line[index:])
                    index = len(line)
                else:
                    out.append(line[index:start])
                    out.append(" " * 4)
                    index = start + 4
                    in_comment = True
        result.append("".join(out))
    return result


def _is_fence_end(line: str, fence: str) -> bool:
    """True when ``line`` closes an open fenced code block."""
    stripped = line.strip()
    return stripped.startswith(fence[0] * len(fence)) and set(stripped) == {fence[0]}


def _frontmatter_end(lines: list[str]) -> int:
    """Return the index just past a leading YAML frontmatter block, or ``0``.

    A frontmatter block is a ``---`` line, at least one ``key:`` line, and a
    closing ``---`` (or ``...``) line near the top of the file. Without this
    skip, the closing ``---`` would be read as a setext heading underline and
    manufacture a phantom heading from the last frontmatter line.
    """
    if not lines or lines[0].strip() != "---":
        return 0
    seen_key = False
    for index in range(1, min(len(lines), 512)):
        stripped = lines[index].strip()
        if stripped in ("---", "..."):
            return index + 1 if seen_key else 0
        if re.match(r"^[\w][\w.-]*\s*:", lines[index]):
            seen_key = True
    return 0


def parse_document(path: Path, rel_path: str, text: str) -> Document:
    """Parse ``text`` into a :class:`~naabcheck.model.Document`."""
    # Defence in depth: callers normally decode with utf-8-sig, but a BOM
    # that survives (or a doubly-marked file) must not hide the first heading.
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    doc = Document(path=path, rel_path=rel_path, lines=lines)

    body_start = _frontmatter_end(lines)
    # HTML comments are invisible when rendered: parse the comment-blanked
    # lines so commented-out headings/links/fields do not count as content
    # (doc.lines keeps the originals for hygiene checks and line numbers).
    parse_lines = blank_html_comments_lines(lines)
    _parse_headings(doc, parse_lines, body_start)
    _parse_links(doc, parse_lines, body_start)
    _parse_metadata_and_controls(doc, parse_lines)
    return doc


def _parse_headings(doc: Document, lines: list[str], start: int = 0) -> None:
    """Populate ``doc.headings`` with ``(level, text, line_number)`` tuples."""
    fence: str | None = None
    previous_index: int | None = None

    for index in range(start, len(lines)):
        line = lines[index]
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
            # An ATX heading line must never become setext heading text when a
            # ``---`` rule follows it.
            previous_index = None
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

    doc.unterminated_fence = fence is not None


#: An inline link with an empty destination: ``[text]()``. ``INLINE_LINK_RE``
#: requires a non-empty target, so without this pattern a broken empty link
#: would be invisible to every check.
_EMPTY_INLINE_LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*\)")


def _parse_links(doc: Document, lines: list[str], start: int = 0) -> None:
    """Extract inline links, reference definitions and bare URLs.

    Inline code spans are blanked before every extraction: syntax shown
    inside backticks (`` `[x](missing.md)` ``, `` `https://…` ``) is
    demonstration text, not a link the reader can follow.
    """
    in_code = False
    fence: str | None = None
    open_run = 0
    pending_text = ""
    pending_line_no = 0
    pending_count = 0

    for index in range(start, len(lines)):
        line = lines[index]
        if fence is None:
            opened = match_fence_open(line)
            if opened is not None:
                fence = opened
                in_code = True
                open_run = 0
                pending_text = ""
                continue
        else:
            if _is_fence_end(line, fence):
                fence = None
                in_code = False
                open_run = 0
                pending_text = ""
                continue
            in_code = True

        if in_code:
            continue

        # Stateful blanking: a code span may open here and close lines later.
        blanked, open_run = _blank_line_stateful(line, open_run)

        # Multiline links: a link destination or <a> tag may wrap onto the
        # next line(s). Accumulate until the construct closes (bounded),
        # attributing the link to its first line.
        if pending_text:
            blanked = pending_text + " " + blanked.strip()
            link_line_no = pending_line_no
            pending_count += 1
        else:
            link_line_no = index + 1
            pending_count = 0
        last_inline = blanked.rfind("](")
        incomplete = (
            last_inline != -1 and ")" not in blanked[last_inline + 2:]
        ) or re.search(r"<a\b[^>]*$", blanked) is not None
        if incomplete and pending_count < 3:
            pending_text = blanked
            pending_line_no = link_line_no
            continue
        pending_text = ""

        definition = REF_LINK_DEF_RE.match(blanked) if link_line_no == index + 1 else None
        if definition:
            label = definition.group("label").strip().lower()
            # CommonMark: the first definition of a label wins.
            if label not in doc.reference_links:
                target = (definition.group("angle") or definition.group("target") or "").strip()
                doc.reference_links[label] = target
        else:
            for match in REF_LINK_USE_RE.finditer(blanked):
                label = (match.group(2) or match.group(1)).strip().lower()
                if label:
                    doc.reference_usages.append((label, link_line_no))

        for match in INLINE_LINK_RE.finditer(blanked):
            target = match.group("target").strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1]
            doc.links.append((target, link_line_no))

        for _match in _EMPTY_INLINE_LINK_RE.finditer(blanked):
            doc.links.append(("", link_line_no))

        for match in HTML_LINK_RE.finditer(blanked):
            href = (
                match.group("dq")
                or match.group("sq")
                or match.group("uq")
                or ""
            )
            doc.links.append((href.strip(), link_line_no))

        for match in BARE_URL_RE.finditer(blanked):
            doc.bare_urls.append((match.group(0).rstrip(".,;:"), link_line_no))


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
        # Only a bullet at the field indent (0-1 spaces) starts a fresh
        # list item; an indented sub-bullet (for example a URL list under
        # References) is continuation content of the current field.
        is_top_level_bullet = bool(re.match(r"^\s{0,1}[-*]\s+", raw))

        # Field-shaped bullets count as fields only at the field indent
        # (0-1 spaces); an indented ``- **Requirement:**``-shaped line is
        # a sub-bullet of the current field, not a new field hijacking
        # its continuation lines.
        indent = len(raw) - len(raw.lstrip(" "))
        if bullet and indent <= 1:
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
            seen_lower: set[str] = set()
            for item in _collect_field_bullets(lines, start, end):
                if item.name.lower() in seen_lower:
                    # Keep the first declaration and record the duplicate
                    # so the validator can flag it; silently letting the
                    # last value win hid conflicting metadata. Comparison
                    # is case-insensitive (``Status`` vs ``status``).
                    doc.metadata_duplicates.append(item.name)
                    continue
                seen_lower.add(item.name.lower())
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
