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


#: Whitespace characters a rendered heading may contain that slugifiers
#: treat as word separators: tab, no-break space, NEL, and the Unicode
#: line/paragraph separators and other space separators. Normalising them
#: to a plain space keeps ``Tab<TAB>Here`` from slugifying to ``tabhere``.
_HEADING_WHITESPACE_RE = re.compile(
    "[\t\u00a0\u0085\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]"
)


def _heading_plain_text(text: str, *, include_image_alt: bool = True) -> str:
    """Return the rendered text content of a heading.

    Both GitHub and MkDocs slugify the *rendered* heading text, not the
    raw Markdown source: links contribute their link text, HTML tags
    their inner text, entities are decoded, and emphasis markers
    disappear. Slugifying raw source instead leaks artefacts such as
    ``guideguidemd`` or ``foo-spanbarspan``.

    Images differ by renderer: GitHub includes the alt text in the
    anchor, while Python-Markdown's ``toc`` extension slugifies only the
    heading's text nodes, so an image contributes nothing there
    (``# ![Alt](i.png) Heading`` gets ``id="heading"`` on the site).
    """
    plain = strip_inline_code(text)
    if include_image_alt:
        plain = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", plain)
        plain = re.sub(r"!\[([^\]]*)\]\[[^\]]*\]", r"\1", plain)
    else:
        # Inline, reference-style and shortcut images all render as an
        # <img> with no text node, so they contribute nothing to the slug.
        plain = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", plain)
        plain = re.sub(r"!\[[^\]]*\]\[[^\]]*\]", "", plain)
        plain = re.sub(r"!\[[^\]]*\]", "", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\[([^\]]*)\]\[[^\]]*\]", r"\1", plain)
    plain = re.sub(r"<[^>]+>", "", plain)
    plain = html.unescape(plain)
    # After entity decoding, so ``&nbsp;`` also becomes a word separator.
    plain = _HEADING_WHITESPACE_RE.sub(" ", plain)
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


_ATTR_TOKEN_RE = re.compile(
    r"""^(?:[.#][\w-]+|[\w-]+(?:=(?:'[^']*'|"[^"]*"|[^\s'"]+))?)$"""
)


def _is_attr_list(content: str) -> bool:
    """Return whether ``content`` is a plausible attr_list block body.

    Every whitespace-separated token must be a class (``.cls``), an id
    (``#id``), a ``key=value`` pair (value optionally quoted) or a bare
    attribute name; anything else (``{see: page 3!}``) is literal heading
    text that attr_list leaves in place, so it belongs in the slug.
    """
    tokens = re.findall(r"""[^\s=]+=(?:'[^']*'|"[^"]*")|\S+""", content.strip())
    return bool(tokens) and all(_ATTR_TOKEN_RE.match(token) for token in tokens)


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
    # attr_list: a trailing attribute block sets the HTML id verbatim on
    # the published site when it carries an ``#id`` token, wherever the
    # token sits in the block (``{.class #id}`` and ``{#id .class}`` are
    # equivalent). A block without an id (``{.class}``) is still consumed
    # by attr_list, so it must not leak into the slug. GitHub ignores the
    # syntax and slugifies it literally.
    attr_match = re.search(r"\{([^{}]*)\}\s*$", text)
    custom_id = None
    heading_text = text
    if attr_match and _is_attr_list(attr_match.group(1)):
        heading_text = text[: attr_match.start()]
        id_match = re.search(r"(?:^|\s)#([\w-]+)", attr_match.group(1))
        if id_match:
            custom_id = id_match.group(1)
    if custom_id is not None:
        # Python-Markdown does not uniquify an explicit id: two headings
        # declaring ``{#dup}`` both render ``id="dup"``. The id is still
        # recorded in ``seen`` so a later natural slug that collides with
        # it receives the ``_1`` suffix, as ``toc`` does.
        if seen is not None:
            seen.add(custom_id)
        return custom_id
    value = unicodedata.normalize(
        "NFKD", _heading_plain_text(heading_text, include_image_alt=False)
    )
    value = value.encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^\w\s-]", "", value).strip().lower()
    value = re.sub(r"[-\s]+", "-", value)
    if seen is None:
        # toc.unique still applies to an empty slug (an image-only
        # heading renders id="_1"), even without a seen set.
        return value or "_1"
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
