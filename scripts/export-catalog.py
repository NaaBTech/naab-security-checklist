#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Export the NaaB Security Checklist catalog to JSON, CSV and Excel.

Licensed under the Apache License, Version 2.0.

Usage:
    py -3 scripts/export-catalog.py --out-dir dist/catalog
    python3 scripts/export-catalog.py --out-dir dist/catalog
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import stat
import sys
import tempfile
import zipfile
from xml.sax.saxutils import escape as _xml_escape
from collections import Counter
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from naabcheck.model import CONTROL_REGISTRY_CSV, REPO_ROOT  # noqa: E402
from naabcheck.registry import (  # noqa: E402
    load_control_registry,
    load_source_registry,
    read_csv_rows,
)
from naabcheck.report import load_documents  # noqa: E402

CONTROL_CSV_FIELDS = (
    "control_id",
    "title",
    "domain",
    "checklist_id",
    "file",
    "document_type",
    "priority",
    "verification_type",
    "requirement",
    "security_objective",
    "risk",
    "applicability",
    "verification_procedure",
    "expected_result",
    "evidence",
    "remediation",
    "references",
)

MAPPING_CSV_FIELDS = (
    "source_file",
    "internal_control_id",
    "external_standard",
    "external_control_id",
    "external_version",
    "relationship",
    "notes",
)

#: Exact header every ``docs/mappings/*.csv`` input must declare. A
#: renamed/reordered column must fail loudly instead of exporting
#: empty strings for the fields it no longer recognises.
MAPPING_SOURCE_FIELDS = (
    "internal_control_id",
    "external_standard",
    "external_control_id",
    "external_version",
    "relationship",
    "notes",
)


def _csv_safe(value: str) -> str:
    """Neutralise spreadsheet formula injection in one CSV cell.

    A cell starting with ``=``, ``+``, ``-``, ``@``, tab or CR (after
    any leading spaces, which spreadsheet importers may trim) is
    prefixed with an apostrophe so it imports as text, never as a
    formula. JSON output keeps the original value; only the CSV
    rendering is neutralised.
    """
    if value and value.lstrip(" ")[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + value
    return value


def _field_text(control, key: str) -> str:
    """Return full normalized text of a control field (including continuations)."""
    field = control.field_map().get(key)
    if field is None:
        return ""
    parts = [field.value.strip()] if field.value.strip() else []
    for line in field.continuation_lines:
        stripped = line.strip()
        if stripped:
            parts.append(stripped)
    return " ".join(parts)


def build_catalog(root: Path) -> tuple[dict, list[dict], list[dict]]:
    """Build structured JSON catalog plus flat control and mapping row lists.

    Raises :class:`ValueError` on any input that cannot be exported
    faithfully: an unreadable/invalid-UTF-8 document, a malformed
    mapping CSV, a duplicate ``source_id``, or an exported control
    count that disagrees with the control registry. Exporting a
    silently truncated catalog is worse than exporting nothing.
    """
    docs_dir = root / "docs"
    unreadable: list[str] = []
    documents = load_documents(root, unreadable)
    if unreadable:
        raise ValueError(
            "unreadable document(s) cannot be exported: "
            + "; ".join(unreadable)
        )
    sources = load_source_registry(root)

    controls_out: list[dict] = []
    checklists_out: list[dict] = []
    profiles_out: list[dict] = []
    priorities: Counter[str] = Counter()
    verifications: Counter[str] = Counter()

    for rel, doc in sorted(documents.items()):
        parts = rel.split("/")
        if len(parts) < 2:
            continue
        domain_dir = parts[1] if parts[0] == "docs" else parts[0]
        if not (
            domain_dir[:2].isdigit() and domain_dir[2:3] == "-"
            or domain_dir == "profiles"
        ):
            continue
        name = Path(rel).name
        if name == "index.md":
            continue
        if domain_dir == "00-overview":
            continue

        is_profile = domain_dir == "profiles" or name.endswith("-profile.md")
        doc_type = "profile" if is_profile else "checklist"
        meta = {k: v.value.strip() for k, v in doc.metadata.items()}
        checklist_id = meta.get("Checklist ID", "")

        entry = {
            "file": rel,
            "domain": domain_dir,
            "document_type": doc_type,
            "checklist_id": checklist_id,
            "status": meta.get("Status", ""),
            "review_state": meta.get("Review State", ""),
            "version": meta.get("Version", ""),
            "control_count": len(doc.controls),
        }
        if is_profile:
            profiles_out.append(entry)
        else:
            checklists_out.append(entry)

        for control in doc.controls:
            priority = _field_text(control, "priority")
            ver_type = _field_text(control, "verificationtype")
            priorities[priority] += 1
            verifications[ver_type] += 1
            controls_out.append(
                {
                    "control_id": control.control_id,
                    "title": control.title.strip(),
                    "domain": domain_dir,
                    "checklist_id": checklist_id,
                    "file": rel,
                    "document_type": doc_type,
                    "priority": priority,
                    "verification_type": ver_type,
                    "requirement": _field_text(control, "requirement"),
                    "security_objective": _field_text(control, "securityobjective"),
                    "risk": _field_text(control, "risk"),
                    "applicability": _field_text(control, "applicability"),
                    "verification_procedure": _field_text(
                        control, "verificationprocedure"
                    ),
                    "expected_result": _field_text(control, "expectedresult"),
                    "evidence": _field_text(control, "evidence"),
                    "remediation": _field_text(control, "remediation"),
                    "references": _field_text(control, "references"),
                }
            )

    mappings_out: list[dict] = []
    mappings_dir = docs_dir / "mappings"
    if mappings_dir.is_dir():
        for csv_path in sorted(mappings_dir.glob("*.csv")):
            # read_csv_rows validates the exact header, decodes
            # utf-8-sig, and raises on truncated/extra-field rows or
            # malformed quoting instead of exporting empty fields.
            for row in read_csv_rows(csv_path, MAPPING_SOURCE_FIELDS):
                mappings_out.append(
                    {
                        "source_file": csv_path.name,
                        "internal_control_id": row["internal_control_id"],
                        "external_standard": row["external_standard"],
                        "external_control_id": row["external_control_id"],
                        "external_version": row["external_version"],
                        "relationship": row["relationship"],
                        "notes": row["notes"],
                    }
                )

    # Cross-check against the append-only registry when one is
    # present: the exported (defined) controls must be exactly the
    # registry's Draft/Published rows. A mismatch means the documents
    # and registry have drifted and the catalog would publish that
    # drift as fact.
    if (root / CONTROL_REGISTRY_CSV).is_file():
        registry = load_control_registry(root)
        registered_defined = sum(
            1
            for record in registry.values()
            if record.status in {"Draft", "Published"}
        )
        if registered_defined != len(controls_out):
            raise ValueError(
                f"exported {len(controls_out)} control(s) but the "
                f"control registry holds {registered_defined} "
                "Draft/Published row(s); run "
                "'py -3 scripts/build-registry.py --check' and fix the "
                "drift before exporting"
            )

    sources_out = [
        {
            "source_id": s.source_id,
            "name": s.name,
            "current_version": s.current_version,
            "publication_date": s.publication_date,
            "verification_date": s.verification_date,
            "status": s.status,
            "canonical_url": s.canonical_url,
            "license": s.license,
            "notes": s.notes,
        }
        for s in sorted(sources, key=lambda rec: rec.source_id)
    ]

    catalog = {
        "schema_version": "1.0.0",
        "project": "NaaB Security Checklist",
        "license_docs": "CC-BY-SA-4.0",
        "license_scripts": "Apache-2.0",
        "summary": {
            "checklists": len(checklists_out),
            "profiles": len(profiles_out),
            "total_security_documents": len(checklists_out) + len(profiles_out),
            "controls": len(controls_out),
            "mappings": len(mappings_out),
            "sources": len(sources_out),
            "priorities": dict(sorted(priorities.items())),
            "verification_types": dict(sorted(verifications.items())),
        },
        "checklists": checklists_out,
        "profiles": profiles_out,
        "controls": controls_out,
        "mappings": mappings_out,
        "sources": sources_out,
    }
    return catalog, controls_out, mappings_out


def _render_csv(rows: list[dict], fields: tuple[str, ...]) -> str:
    """Render rows as CSV text with formula-injection neutralisation."""
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({field: _csv_safe(str(row.get(field, ""))) for field in fields})
    return buffer.getvalue()


def _atomic_write(path: Path, content: str) -> None:
    """Write ``content`` to ``path`` via a fsynced temp file + replace.

    A symlinked target is refused outright: following it would write
    the catalog wherever the link points, outside the chosen out-dir.
    Preserves the existing target file's permission bits when replacing;
    new files keep ``mkstemp``'s owner-only default mode.
    """
    if path.is_symlink():
        raise ValueError(f"refusing to write through symlinked file: {path}")
    existing_mode: int | None = None
    if path.exists():
        try:
            existing_mode = stat.S_IMODE(path.stat().st_mode)
        except OSError:
            existing_mode = None
    fd, temporary = tempfile.mkstemp(
        dir=str(path.parent), prefix=f".{path.name}-", suffix=".tmp"
    )
    committed = False
    try:
        with open(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        if existing_mode is not None:
            try:
                os.chmod(temporary, existing_mode)
            except OSError:
                pass  # Windows: chmod only toggles the read-only bit.
        Path(temporary).replace(path)
        committed = True
    finally:
        if not committed:
            Path(temporary).unlink(missing_ok=True)


def _column_letter(index: int) -> str:
    """Return the spreadsheet column letters for a 1-based index."""
    letters = ""
    while index:
        index, remainder = divmod(index - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


def _sheet_xml(rows: list[dict], fields: tuple[str, ...]) -> str:
    """Render one worksheet as inline-string cells.

    Every cell is an inline string, never a formula, so a value that
    starts with ``=``/``+``/``@`` imports as text (the spreadsheet
    formula-injection guard the CSV rendering applies with an
    apostrophe is structural here). Control characters Excel cannot
    store are dropped; tab/newline/carriage-return are kept.
    """
    def clean(value: str) -> str:
        return "".join(
            ch for ch in value if ch in "\t\n\r" or ord(ch) >= 0x20
        )

    last = f"{_column_letter(len(fields))}{len(rows) + 1}"
    parts = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        (
            '<worksheet xmlns="http://schemas.openxmlformats.org/'
            'spreadsheetml/2006/main">'
        ),
        f'<dimension ref="A1:{last}"/>',
        (
            '<sheetViews><sheetView workbookViewId="0">'
            '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" '
            'state="frozen"/></sheetView></sheetViews>'
        ),
        "<sheetData>",
    ]
    all_rows = [dict(zip(fields, fields)), *rows]
    for row_number, row in enumerate(all_rows, start=1):
        parts.append(f'<row r="{row_number}">')
        for column, field in enumerate(fields, start=1):
            value = _xml_escape(clean(str(row.get(field, ""))))
            ref = f"{_column_letter(column)}{row_number}"
            parts.append(
                f'<c r="{ref}" t="inlineStr"><is>'
                f'<t xml:space="preserve">{value}</t></is></c>'
            )
        parts.append("</row>")
    parts.append("</sheetData>")
    parts.append(f'<autoFilter ref="A1:{last}"/>')
    parts.append("</worksheet>")
    return "".join(parts)


def _render_xlsx(sheets: list[tuple[str, list[dict], tuple[str, ...]]]) -> bytes:
    """Render a minimal, deterministic .xlsx workbook (stdlib only).

    No third-party dependency (openpyxl) is added for one export
    format; the workbook is the standard zip of XML parts with a
    fixed timestamp so identical input gives identical bytes.
    """
    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        (
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
            'content-types">'
        ),
        (
            '<Default Extension="rels" ContentType="application/vnd.'
            'openxmlformats-package.relationships+xml"/>'
        ),
        '<Default Extension="xml" ContentType="application/xml"/>',
        (
            '<Override PartName="/xl/workbook.xml" ContentType="application/'
            'vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        ),
    ]
    workbook_sheets = []
    workbook_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        (
            '<Relationships xmlns="http://schemas.openxmlformats.org/'
            'package/2006/relationships">'
        ),
    ]
    parts: dict[str, str] = {}
    for index, (name, rows, fields) in enumerate(sheets, start=1):
        content_types.append(
            f'<Override PartName="/xl/worksheets/sheet{index}.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.'
            'spreadsheetml.worksheet+xml"/>'
        )
        workbook_sheets.append(
            f'<sheet name="{_xml_escape(name, {chr(34): "&quot;"})}" '
            f'sheetId="{index}" r:id="rId{index}"/>'
        )
        workbook_rels.append(
            f'<Relationship Id="rId{index}" Type="http://schemas.'
            'openxmlformats.org/officeDocument/2006/relationships/'
            f'worksheet" Target="worksheets/sheet{index}.xml"/>'
        )
        parts[f"xl/worksheets/sheet{index}.xml"] = _sheet_xml(rows, fields)
    content_types.append("</Types>")
    workbook_rels.append("</Relationships>")
    parts["[Content_Types].xml"] = "".join(content_types)
    parts["_rels/.rels"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/'
        'package/2006/relationships"><Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/'
        'relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    parts["xl/workbook.xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/'
        'spreadsheetml/2006/main" xmlns:r="http://schemas.'
        'openxmlformats.org/officeDocument/2006/relationships">'
        f"<sheets>{''.join(workbook_sheets)}</sheets></workbook>"
    )
    parts["xl/_rels/workbook.xml.rels"] = "".join(workbook_rels)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(parts):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o644 << 16
            archive.writestr(info, parts[name].encode("utf-8"))
    return buffer.getvalue()


def _atomic_write_bytes(path: Path, content: bytes) -> None:
    """Bytes twin of :func:`_atomic_write` (same symlink/mode rules)."""
    if path.is_symlink():
        raise ValueError(f"refusing to write through symlinked file: {path}")
    existing_mode: int | None = None
    if path.exists():
        try:
            existing_mode = stat.S_IMODE(path.stat().st_mode)
        except OSError:
            existing_mode = None
    fd, temporary = tempfile.mkstemp(
        dir=str(path.parent), prefix=f".{path.name}-", suffix=".tmp"
    )
    committed = False
    try:
        with open(fd, "wb") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        if existing_mode is not None:
            try:
                os.chmod(temporary, existing_mode)
            except OSError:
                pass  # Windows: chmod only toggles the read-only bit.
        Path(temporary).replace(path)
        committed = True
    finally:
        if not committed:
            Path(temporary).unlink(missing_ok=True)


def write_catalog(root: Path, out_dir: Path) -> dict:
    """Write the catalog exports to ``out_dir``.

    Writes ``catalog.json``, ``controls.csv``, ``mappings.csv`` and
    ``controls.xlsx`` (Controls + Mappings sheets, for spreadsheet
    assessment work). All payloads are rendered before anything is
    written, and
    each file is replaced atomically, so a failed export never leaves
    a half-updated catalog behind.
    """
    catalog, controls_out, mappings_out = build_catalog(root)
    payloads = {
        "catalog.json": json.dumps(catalog, indent=2, ensure_ascii=False) + "\n",
        "controls.csv": _render_csv(controls_out, CONTROL_CSV_FIELDS),
        "mappings.csv": _render_csv(mappings_out, MAPPING_CSV_FIELDS),
    }
    xlsx_payload = _render_xlsx(
        [
            ("Controls", controls_out, CONTROL_CSV_FIELDS),
            ("Mappings", mappings_out, MAPPING_CSV_FIELDS),
        ]
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in [*payloads, "controls.xlsx"]:
        if (out_dir / name).is_symlink():
            raise ValueError(
                f"refusing to write through symlinked file: {out_dir / name}"
            )
    for name, content in payloads.items():
        _atomic_write(out_dir / name, content)
    _atomic_write_bytes(out_dir / "controls.xlsx", xlsx_payload)
    return catalog["summary"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Export the NaaB Security Checklist catalog to JSON, CSV and Excel."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Repository root directory (default: auto-detected).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory for catalog.json, controls.csv, "
        "mappings.csv and controls.xlsx (default: <root>/dist/catalog).",
    )
    args = parser.parse_args(argv)
    root = (args.root or REPO_ROOT).resolve()
    # The default out-dir follows --root: exporting a different tree
    # must not overwrite this repository's dist/catalog.
    out_dir = (args.out_dir or root / "dist" / "catalog").resolve()
    try:
        summary = write_catalog(root, out_dir)
    except (ValueError, OSError) as error:
        print(f"error: catalog export failed: {error}", file=sys.stderr)
        return 1
    print(
        f"Exported {summary['controls']} controls, "
        f"{summary['checklists']} checklists, "
        f"{summary['profiles']} profiles, "
        f"{summary['mappings']} mappings, and "
        f"{summary['sources']} sources to {out_dir}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
