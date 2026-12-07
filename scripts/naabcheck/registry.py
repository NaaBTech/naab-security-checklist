"""Loading of the source registry, control registry and vendored requirement list.

Licensed under the Apache License, Version 2.0.
"""

from __future__ import annotations

import csv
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


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    """Read a UTF-8 CSV file into a list of dictionaries.

    Raises :class:`FileNotFoundError` if the file does not exist and
    :class:`ValueError` if it has no header row.
    """
    if not path.exists():
        raise FileNotFoundError(f"required file not found: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"CSV file has no header row: {path}")
        rows = []
        for index, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(
                    f"CSV row {index} in {path} has extra fields (check quoting)"
                )
            rows.append({(k or "").strip(): (v or "").strip() for k, v in row.items()})
        return rows


def load_source_registry(root: Path) -> list[SourceRecord]:
    """Load the machine-readable source registry."""
    rows = read_csv_rows(root / SOURCE_REGISTRY_CSV)
    records = []
    for row in rows:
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
    """Load the append-only control registry, keyed by control identifier."""
    rows = read_csv_rows(root / CONTROL_REGISTRY_CSV)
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
        if record.control_id:
            registry[record.control_id] = record
    return registry


def load_asvs_requirements(root: Path) -> dict[str, str]:
    """Load the vendored ASVS requirement list.

    Returns a mapping of requirement identifier to requirement description. An
    empty mapping is returned when the vendored file is absent, which disables
    the ASVS authenticity check rather than failing the whole run.
    """
    path = root / ASVS_REQUIREMENTS_CSV
    if not path.exists():
        return {}
    rows = read_csv_rows(path)
    return {
        row.get("req_id", ""): row.get("req_description", "")
        for row in rows
        if row.get("req_id")
    }


def registered_urls(sources: list[SourceRecord]) -> set[str]:
    """Return the set of canonical URLs present in the source registry."""
    urls = set()
    for source in sources:
        if source.canonical_url:
            urls.add(source.canonical_url.rstrip("/"))
        for match in _urls_in(source.notes):
            urls.add(match.rstrip("/"))
    return urls


def _urls_in(text: str) -> set[str]:
    """Extract absolute HTTP(S) URLs from a free-text field."""
    import re

    return set(re.findall(r"https?://[^\s<>)\]\"']+", text or ""))
