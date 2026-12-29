# SPDX-License-Identifier: Apache-2.0
"""Loading of the source registry, control registry and vendored requirement list.

Licensed under the Apache License, Version 2.0.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path

from .model import (
    ASVS_REQUIREMENTS_CSV,
    CONTROL_REGISTRY_CSV,
    SOURCE_REGISTRY_CSV,
)


@dataclass
class SourceRecord:
    """One row of ``references/source-registry.csv``."""

    source_id: str
    name: str
    current_version: str
    publication_date: str
    verification_date: str
    status: str
    canonical_url: str
    license: str
    notes: str


@dataclass
class ControlRecord:
    """One row of ``references/control-registry.csv``."""

    control_id: str
    title: str
    checklist_id: str
    domain_code: str
    status: str
    first_published: str
    last_reviewed: str
    successor_id: str


#: Column layout of ``references/source-registry.csv``.
SOURCE_REGISTRY_FIELDS = (
    "source_id",
    "name",
    "current_version",
    "publication_date",
    "verification_date",
    "status",
    "canonical_url",
    "license",
    "notes",
)

#: Column layout of ``references/control-registry.csv``.
CONTROL_REGISTRY_FIELDS = (
    "control_id",
    "title",
    "checklist_id",
    "domain_code",
    "status",
    "first_published",
    "last_reviewed",
    "successor_id",
)


def read_csv_rows(
    path: Path, expected_fields: tuple[str, ...] | None = None
) -> list[dict[str, str]]:
    """Read a UTF-8 CSV file into a list of dictionaries.

    Raises :class:`FileNotFoundError` if the file does not exist and
    :class:`ValueError` if it has no header row, if the header has duplicate
    or (when ``expected_fields`` is given) unexpected column names, or if a
    row has extra fields. Each row carries a ``_line`` entry with its
    physical line number in the file, so blank lines cannot shift reported
    line numbers.
    """
    if not path.exists():
        raise FileNotFoundError(f"required file not found: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        # strict=True turns malformed quoting (an unterminated quoted
        # field swallowing the rest of the file) into a csv.Error
        # instead of a silently merged mega-row.
        reader = csv.DictReader(handle, strict=True)
        if reader.fieldnames is None:
            raise ValueError(f"CSV file has no header row: {path}")
        fieldnames = [(name or "").strip() for name in reader.fieldnames]
        if len(set(fieldnames)) != len(fieldnames):
            raise ValueError(f"CSV header in {path} has duplicate column names")
        if expected_fields is not None and tuple(fieldnames) != tuple(expected_fields):
            raise ValueError(
                f"CSV header in {path} is {fieldnames!r}; "
                f"expected {list(expected_fields)!r}"
            )
        rows = []
        try:
            for row in reader:
                if None in row:
                    raise ValueError(
                        f"CSV row {reader.line_num} in {path} has extra fields (check quoting)"
                    )
                truncated = [key for key, value in row.items() if value is None]
                if truncated:
                    # DictReader fills missing trailing fields with None. A
                    # truncated row must fail loudly here instead of loading
                    # with silently emptied dates/statuses downstream.
                    raise ValueError(
                        f"CSV row {reader.line_num} in {path} is truncated "
                        f"(no value for {truncated}); check quoting"
                    )
                record = {(k or "").strip(): (v or "").strip() for k, v in row.items()}
                record["_line"] = str(reader.line_num)
                rows.append(record)
        except csv.Error as error:
            # csv.Error is not a ValueError subclass (e.g. field larger
            # than csv.field_size_limit); normalise it so every caller's
            # (ValueError) handling reports it as an unreadable registry
            # instead of a traceback.
            raise ValueError(f"CSV error in {path}: {error}") from error
        return rows


def load_source_registry(root: Path) -> list[SourceRecord]:
    """Load the machine-readable source registry.

    Raises :class:`ValueError` on a duplicate ``source_id``: consumers
    key sources by identifier (the catalog export sorts and counts
    them), so a second row for the same identifier is corruption that
    must fail loudly instead of exporting twice.
    """
    rows = read_csv_rows(root / SOURCE_REGISTRY_CSV, SOURCE_REGISTRY_FIELDS)
    records = []
    seen_ids: set[str] = set()
    for row in rows:
        if not row.get("source_id", ""):
            raise ValueError(
                f"source registry row {row.get('_line', '?')} in "
                f"{SOURCE_REGISTRY_CSV} has an empty source_id"
            )
        if row["source_id"] in seen_ids:
            raise ValueError(
                f"duplicate source_id '{row['source_id']}' in "
                f"{SOURCE_REGISTRY_CSV} (row {row.get('_line', '?')}); "
                "the source registry must hold one row per identifier"
            )
        seen_ids.add(row["source_id"])
        records.append(
            SourceRecord(
                source_id=row.get("source_id", ""),
                name=row.get("name", ""),
                current_version=row.get("current_version", ""),
                publication_date=row.get("publication_date", ""),
                verification_date=row.get("verification_date", ""),
                status=row.get("status", ""),
                canonical_url=row.get("canonical_url", ""),
                license=row.get("license", ""),
                notes=row.get("notes", ""),
            )
        )
    return records


def load_control_registry(root: Path) -> dict[str, ControlRecord]:
    """Load the append-only control registry, keyed by control identifier.

    Raises :class:`ValueError` on a duplicate ``control_id``: the registry is
    append-only, so a second row for the same identifier is corruption that
    must be reported, not silently overwritten.
    """
    rows = read_csv_rows(root / CONTROL_REGISTRY_CSV, CONTROL_REGISTRY_FIELDS)
    registry: dict[str, ControlRecord] = {}
    for row in rows:
        record = ControlRecord(
            control_id=row.get("control_id", ""),
            title=row.get("title", ""),
            checklist_id=row.get("checklist_id", ""),
            domain_code=row.get("domain_code", ""),
            status=row.get("status", ""),
            first_published=row.get("first_published", ""),
            last_reviewed=row.get("last_reviewed", ""),
            successor_id=row.get("successor_id", ""),
        )
        if not record.control_id:
            raise ValueError(
                f"control registry row {row.get('_line', '?')} in "
                f"{CONTROL_REGISTRY_CSV} has an empty control_id; a blank-ID "
                "row is corruption, not a skippable record"
            )
        if record.control_id in registry:
            raise ValueError(
                f"duplicate control_id '{record.control_id}' in "
                f"{CONTROL_REGISTRY_CSV} (row {row.get('_line', '?')}); "
                "the append-only registry must hold one row per identifier"
            )
        registry[record.control_id] = record
    return registry


def successor_cycle_ids(registry: dict[str, ControlRecord]) -> set[str]:
    """Return the control IDs that are part of a successor cycle.

    A successor chain must terminate: ``A -> B -> A`` (or longer loops)
    is corruption exactly like a self-successor, and both gates must
    reject it. Chains ending at a missing ID are reported separately
    by the dangling-successor checks.
    """
    in_cycle: set[str] = set()
    for start in registry:
        seen: dict[str, int] = {}
        node = start
        step = 0
        while node in registry and node not in seen:
            seen[node] = step
            step += 1
            # getattr: callers may pass lightweight record doubles.
            node = getattr(registry[node], "successor_id", "") or ""
        if node in seen:
            in_cycle.update(
                member for member, index in seen.items() if index >= seen[node]
            )
    return in_cycle


def load_asvs_requirements(root: Path) -> dict[str, str]:
    """Load the vendored ASVS requirement list.

    Returns a mapping of requirement identifier to requirement description.
    Raises :class:`FileNotFoundError` when the vendored file is absent so
    callers can distinguish "missing" (suppress dependent cascades, report
    the root cause once) from "present but empty".
    """
    path = root / ASVS_REQUIREMENTS_CSV
    if not path.exists():
        raise FileNotFoundError(f"required file not found: {path}")
    rows = read_csv_rows(path)
    requirements: dict[str, str] = {}
    for row in rows:
        req_id = row.get("req_id", "")
        if not req_id:
            continue
        if req_id in requirements:
            raise ValueError(
                f"duplicate req_id '{req_id}' in {ASVS_REQUIREMENTS_CSV} "
                f"(row {row.get('_line', '?')})"
            )
        requirements[req_id] = row.get("req_description", "")
    return requirements


def normalize_url(url: str) -> str:
    """Normalise a URL for registry comparison.

    Scheme and host are lower-cased, any fragment is dropped, and trailing
    slashes are removed, so ``HTTPS://Example.ORG/a/#x`` and
    ``https://example.org/a`` compare equal. Userinfo is significant and
    preserved verbatim: ``https://user@example.org/`` is a different
    citation target from ``https://example.org/``, and dropping it would
    let a credential-bearing URL pass as the registered canonical one.
    """
    from urllib.parse import urlparse

    stripped = url.strip()
    # Browsers (WHATWG URL) treat a backslash as a slash in the
    # authority and path of a special-scheme URL, so
    # ``https://example.org\@evil.example/`` resolves to host
    # ``example.org`` — while urlparse reads the host as
    # ``evil.example`` with userinfo ``example.org\``. Mirror the
    # browser: rewrite backslashes before the query/fragment, where
    # they are path separators, and leave query/fragment bytes alone.
    scheme_match = re.match(r"(?i)(https?)://", stripped)
    if scheme_match:
        head, sep, tail = stripped.partition("?")
        if not sep:
            head, sep, tail = stripped.partition("#")
        stripped = head.replace("\\", "/") + sep + tail
    try:
        parsed = urlparse(stripped)
    except ValueError:
        # urlparse raises on malformed bracketed hosts such as
        # ``https://[::1/path``. Normalisation must never crash the
        # validator; fall back to the raw (fragment-stripped) string so
        # the URL is reported as unregistered/invalid downstream.
        return stripped.split("#", 1)[0]
    if parsed.scheme and parsed.netloc:
        scheme = parsed.scheme.lower()
        try:
            port = parsed.port
        except ValueError:
            return stripped.split("#", 1)[0]
        # Hostname comparison ignores case, a trailing root dot, and the
        # default port (:443 on https is the same host).
        host = (parsed.hostname or "").lower().rstrip(".")
        if ":" in host:  # IPv6 literal
            host = f"[{host}]"
        is_default_port = (scheme == "https" and port == 443) or (
            scheme == "http" and port == 80
        )
        netloc = host if is_default_port or port is None else f"{host}:{port}"
        if "@" in parsed.netloc:
            # Raw userinfo, verbatim (parsed.username would percent-
            # decode it and merge distinct credential forms).
            userinfo = parsed.netloc.rsplit("@", 1)[0]
            netloc = f"{userinfo}@{netloc}"
        # Percent-decode only unreserved characters (RFC 3986 §2.3) and
        # resolve dot segments, so /%61, /a/../a and /a compare equal while
        # reserved encodings such as %2F stay distinct.
        path = re.sub(
            r"%([0-9A-Fa-f]{2})",
            lambda m: chr(int(m.group(1), 16))
            if chr(int(m.group(1), 16)) in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~"
            else m.group(0),
            parsed.path,
        )
        if path:
            import posixpath

            path = posixpath.normpath(path)
            if path == ".":
                path = ""
        # Only the path's trailing slashes are insignificant. Stripping
        # the whole rebuilt URL would also eat a significant trailing
        # slash inside the query string and merge distinct URLs.
        rebuilt = f"{scheme}://{netloc}{path.rstrip('/')}"
        if parsed.query:
            rebuilt += f"?{parsed.query}"
        return rebuilt
    base = stripped.split("#", 1)[0]
    if "?" in base:
        head, query = base.split("?", 1)
        return f"{head.rstrip('/')}?{query}"
    return base.rstrip("/")


def registered_urls(sources: list[SourceRecord]) -> set[str]:
    """Return the set of canonical URLs present in the source registry.

    Only the ``canonical_url`` column whitelists a citation. URLs that
    merely appear in the free-text ``notes`` column do not: notes are
    commentary (they may quote a superseded or illustrative address),
    and letting them whitelist would let any URL be registered by
    mentioning it in prose, bypassing the canonical-URL review.
    """
    return {
        normalize_url(source.canonical_url)
        for source in sources
        if source.canonical_url
    }


def _urls_in(text: str) -> set[str]:
    """Extract absolute HTTP(S) URLs from a free-text field.

    Extraction only — callers must not treat the result as registered
    (see :func:`registered_urls`).
    """
    found = re.findall(r"https?://[^\s<>)\]\"']+", text or "", re.IGNORECASE)
    # Sentence punctuation glued to the end of a URL in prose ("see
    # https://example.org/spec.") is not part of the URL.
    return {url.rstrip(".,;:!?") for url in found}
