# SPDX-License-Identifier: Apache-2.0
"""Heading anchor slugification helpers for GitHub and MkDocs.

Licensed under the Apache License, Version 2.0.

This module intentionally has no intra-package imports so both ``model`` and
``parser`` can use it without introducing an import cycle.
"""

from __future__ import annotations

import html
import re
import unicodedata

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
