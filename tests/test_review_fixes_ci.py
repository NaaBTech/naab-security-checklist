# SPDX-License-Identifier: Apache-2.0
"""Regression tests for the CI / requirements review fixes.

Licensed under the Apache License, Version 2.0.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
HASH = "a" * 64


def _load_check_requirements():
    path = REPO_ROOT / "scripts" / "check-requirements.py"
    spec = importlib.util.spec_from_file_location("check_requirements", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    # Register before exec: dataclasses resolve the module via sys.modules.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


check_requirements = _load_check_requirements()


def _write_pair(tmp_path: Path, direct: str, lock: str) -> list[str]:
    direct_path = tmp_path / "requirements-dev.txt"
    lock_path = tmp_path / "requirements-dev.lock"
    direct_path.write_text(direct, encoding="utf-8")
    lock_path.write_text(lock, encoding="utf-8")
    return check_requirements.check_pair(direct_path, lock_path)


def _locked(name: str, version: str) -> str:
    return f"{name}=={version} \\\n    --hash=sha256:{HASH}\n"


def test_real_repository_requirements_are_in_sync() -> None:
    assert check_requirements.check_requirements(REPO_ROOT) == []


def test_matching_pair_with_extras_marker_and_case_difference(tmp_path: Path) -> None:
    problems = _write_pair(
        tmp_path,
        "# comment\nPyYAML==6.0.5\ncachecontrol[filecache]==0.15.0\n",
        _locked("pyyaml", "6.0.5")
        + f'cachecontrol[filecache]==0.15.0 ; python_version < "3.13" \\\n'
        + f"    --hash=sha256:{HASH}\n"
        + _locked("transitive-only", "1.0"),
    )
    assert problems == []


def test_direct_pin_missing_from_lock_fails(tmp_path: Path) -> None:
    problems = _write_pair(tmp_path, "mkdocs==1.6.1\n", _locked("other", "1.0"))
    assert any("missing from" in problem for problem in problems)


def test_direct_pin_version_drift_fails(tmp_path: Path) -> None:
    # The Dependabot failure mode: .txt bumped, .lock left behind.
    problems = _write_pair(
        tmp_path, "mkdocs==1.7.0\n", _locked("mkdocs", "1.6.1")
    )
    assert any("does not match" in problem for problem in problems)


def test_unhashed_lock_entry_fails(tmp_path: Path) -> None:
    problems = _write_pair(tmp_path, "mkdocs==1.6.1\n", "mkdocs==1.6.1\n")
    assert any("no --hash" in problem for problem in problems)


def test_non_exact_direct_specifier_fails(tmp_path: Path) -> None:
    for direct in ("mkdocs>=1.6\n", "mkdocs~=1.6.1\n", "mkdocs\n", "mkdocs===1.6.1\n"):
        problems = _write_pair(tmp_path, direct, _locked("mkdocs", "1.6.1"))
        assert problems, direct


def test_commented_out_pin_is_ignored(tmp_path: Path) -> None:
    problems = _write_pair(
        tmp_path,
        "mkdocs==1.6.1\n# mike>=2.1\n",
        _locked("mkdocs", "1.6.1"),
    )
    assert problems == []


def _workflow(name: str) -> dict:
    text = (REPO_ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")
    # PyYAML (YAML 1.1) reads the bare `on:` key as boolean True.
    document = yaml.safe_load(text)
    assert isinstance(document, dict)
    return document


def test_pip_audit_audits_both_lock_files() -> None:
    workflow = _workflow("security.yml")
    steps = workflow["jobs"]["python_dependencies"]["steps"]
    audit = [step for step in steps if "pip-audit" in str(step.get("run", ""))]
    assert len(audit) == 1
    run = audit[0]["run"]
    assert "requirements-dev.lock" in run
    assert "requirements-audit.lock" in run
    assert "requirements-dev.txt" not in run


def test_dependabot_github_actions_grouping() -> None:
    document = yaml.safe_load(
        (REPO_ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8")
    )
    actions = next(
        update
        for update in document["updates"]
        if update["package-ecosystem"] == "github-actions"
    )
    groups = actions["groups"]
    assert groups["codeql-actions"]["patterns"] == ["github/codeql-action*"]
    patterns = groups["github-actions"]["patterns"]
    assert "github/*" not in patterns  # would shadow the codeql group
    assert "NaaBTech/*" not in patterns  # reusable-workflow SHAs are manual
    assert groups["github-actions"]["update-types"] == ["minor", "patch"]


def test_scorecard_sarif_upload_runs_always() -> None:
    workflow = _workflow("scorecard.yml")
    steps = workflow["jobs"]["analysis"]["steps"]
    upload = next(step for step in steps if "upload-sarif" in str(step.get("uses", "")))
    assert upload.get("if") == "always()"


def test_first_interaction_permissions_are_event_scoped() -> None:
    workflow = _workflow("first-interaction.yml")
    jobs = workflow["jobs"]
    assert set(jobs) == {"welcome-issue", "welcome-pull-request"}
    issue_permissions = jobs["welcome-issue"]["permissions"]
    pr_permissions = jobs["welcome-pull-request"]["permissions"]
    assert issue_permissions.get("issues") == "write"
    assert "pull-requests" not in issue_permissions
    assert pr_permissions.get("pull-requests") == "write"
    assert "issues" not in pr_permissions
    assert "issues" in jobs["welcome-issue"]["if"]
    assert "pull_request_target" in jobs["welcome-pull-request"]["if"]


def test_docs_build_upload_is_gated_to_main() -> None:
    workflow = _workflow("docs-build.yml")
    steps = workflow["jobs"]["build"]["steps"]
    upload = next(
        step for step in steps if "upload-pages-artifact" in str(step.get("uses", ""))
    )
    assert "refs/heads/main" in upload.get("if", "")


def test_validate_matrix_covers_documented_python_floor() -> None:
    workflow = _workflow("validate.yml")
    validate = workflow["jobs"]["validate"]
    versions = validate["strategy"]["matrix"]["python-version"]
    assert versions == ["3.11", "3.12"]
    assert "strategy" not in workflow["jobs"]["workflows"]
    steps = validate["steps"]
    assert any(
        "check-requirements.py" in str(step.get("run", "")) for step in steps
    )


def _relative_luminance(hex_color: str) -> float:
    channels = [int(hex_color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def test_slate_header_contrast_meets_wcag_aa() -> None:
    css = (REPO_ROOT / "docs" / "assets" / "stylesheets" / "extra.css").read_text(
        encoding="utf-8"
    )
    slate = css.split('[data-md-color-scheme="slate"]', 1)[1]
    foreground = re.search(r"--md-primary-fg-color:\s*(#[0-9a-fA-F]{6})", slate)
    background = re.search(r"--md-primary-bg-color:\s*(#[0-9a-fA-F]{6})", slate)
    assert foreground is not None and background is not None
    lighter, darker = sorted(
        (
            _relative_luminance(foreground.group(1)),
            _relative_luminance(background.group(1)),
        ),
        reverse=True,
    )
    assert (lighter + 0.05) / (darker + 0.05) >= 4.5
