#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Export the NaaB Security Checklist catalog to machine-readable JSON and CSV.

Licensed under the Apache License, Version 2.0.

Usage:
    py -3 scripts/export-catalog.py --out-dir dist/catalog
    python3 scripts/export-catalog.py --out-dir dist/catalog
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from naabcheck.model import REPO_ROOT  # noqa: E402
from naabcheck.registry import load_source_registry  # noqa: E402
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
    """Build structured JSON catalog plus flat control and mapping row lists."""
    docs_dir = root / "docs"
    documents = load_documents(root)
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
            with csv_path.open(encoding="utf-8", newline="") as handle:
                for row in csv.DictReader(handle):
                    mappings_out.append(
                        {
                            "source_file": csv_path.name,
                            "internal_control_id": row.get("internal_control_id", ""),
                            "external_standard": row.get("external_standard", ""),
                            "external_control_id": row.get("external_control_id", ""),
                            "external_version": row.get("external_version", ""),
                            "relationship": row.get("relationship", ""),
                            "notes": row.get("notes", ""),
                        }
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


def write_catalog(root: Path, out_dir: Path) -> dict:
    """Write ``catalog.json``, ``controls.csv``, and ``mappings.csv`` to ``out_dir``."""
    catalog, controls_out, mappings_out = build_catalog(root)
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / "catalog.json"
    json_path.write_text(
        json.dumps(catalog, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    controls_csv = out_dir / "controls.csv"
    with controls_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=CONTROL_CSV_FIELDS, lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(controls_out)

    mappings_csv = out_dir / "mappings.csv"
    with mappings_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=MAPPING_CSV_FIELDS, lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(mappings_out)

    return catalog["summary"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Export the NaaB Security Checklist catalog to JSON and CSV."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=REPO_ROOT,
        help="Repository root directory (default: auto-detected).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=REPO_ROOT / "dist" / "catalog",
        help="Output directory for catalog.json, controls.csv, and mappings.csv.",
    )
    args = parser.parse_args(argv)
    summary = write_catalog(args.root.resolve(), args.out_dir.resolve())
    print(
        f"Exported {summary['controls']} controls, "
        f"{summary['checklists']} checklists, "
        f"{summary['profiles']} profiles, "
        f"{summary['mappings']} mappings, and "
        f"{summary['sources']} sources to {args.out_dir.resolve()}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
