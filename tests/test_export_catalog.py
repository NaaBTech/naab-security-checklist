# SPDX-License-Identifier: Apache-2.0
"""Tests for scripts/export-catalog.py."""

from __future__ import annotations

import csv
import importlib.util
import json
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
