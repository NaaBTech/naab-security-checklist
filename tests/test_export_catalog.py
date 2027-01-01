# SPDX-License-Identifier: Apache-2.0
"""Tests for scripts/export-catalog.py."""

from __future__ import annotations

import csv
import importlib.util
import json
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_exporter():
    script = REPO_ROOT / "scripts" / "export-catalog.py"
    spec = importlib.util.spec_from_file_location("export_catalog", script)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_export_catalog_real_repo(tmp_path: Path) -> None:
    exporter = _load_exporter()
    out_dir = tmp_path / "catalog"
    summary = exporter.write_catalog(REPO_ROOT, out_dir)

    json_path = out_dir / "catalog.json"
    controls_csv = out_dir / "controls.csv"
    mappings_csv = out_dir / "mappings.csv"
    assert json_path.is_file()
    assert controls_csv.is_file()
    assert mappings_csv.is_file()

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == "1.0.0"
    assert summary["checklists"] == 304
    assert summary["profiles"] == 23
    assert summary["controls"] == 2165
    assert summary["mappings"] == 808
    assert summary["sources"] == 255
    assert len(payload["controls"]) == 2165
    assert len(payload["mappings"]) == 808
    assert len(payload["sources"]) == 255

    with controls_csv.open(encoding="utf-8", newline="") as handle:
        ctrl_rows = list(csv.DictReader(handle))
    assert len(ctrl_rows) == 2165
    assert all(r["control_id"] and r["requirement"] for r in ctrl_rows)

    with mappings_csv.open(encoding="utf-8", newline="") as handle:
        map_rows = list(csv.DictReader(handle))
    assert len(map_rows) == 808
    assert all(r["internal_control_id"] and r["external_control_id"] for r in map_rows)


def test_export_catalog_xlsx_and_site_index(tmp_path: Path) -> None:
    exporter = _load_exporter()
    out_dir = tmp_path / "catalog"
    exporter.write_catalog(REPO_ROOT, out_dir)
    xlsx_path = out_dir / "controls.xlsx"
    assert xlsx_path.is_file()
    # Deterministic: a second export is byte-identical.
    out_dir2 = tmp_path / "catalog2"
    exporter.write_catalog(REPO_ROOT, out_dir2)
    assert (out_dir2 / "controls.xlsx").read_bytes() == xlsx_path.read_bytes()

    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(xlsx_path) as archive:
        assert archive.testzip() is None
        controls_sheet = ET.fromstring(
            archive.read("xl/worksheets/sheet1.xml")
        )
        mappings_sheet = ET.fromstring(
            archive.read("xl/worksheets/sheet2.xml")
        )
    # Header + one row per control/mapping; cells are inline strings,
    # never formulas.
    assert len(controls_sheet.findall(".//m:row", ns)) == 2165 + 1
    assert len(mappings_sheet.findall(".//m:row", ns)) == 808 + 1
    assert controls_sheet.find(".//m:f", ns) is None

    # The Control Explorer site index stays in sync with the catalog.
    index = json.loads(
        (REPO_ROOT / "docs/assets/data/controls-index.json").read_text(
            encoding="utf-8"
        )
    )
    payload = json.loads((out_dir / "catalog.json").read_text(encoding="utf-8"))
    assert [c["control_id"] for c in index["controls"]] == [
        c["control_id"] for c in payload["controls"]
    ]
    assert all(
        c["domain"] and c["priority"] and c["verification_type"]
        for c in index["controls"]
    )
