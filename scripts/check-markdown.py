#!/usr/bin/env python3
"""Run the Markdown linter over every applicable Markdown file.

Licensed under the Apache License, Version 2.0.

The lint *policy* is declared once, in this script, and mirrored by the
``ignores`` list in ``.markdownlint-cli2.yaml``. This script discovers the
files, runs ``markdownlint-cli2`` against an explicit file list, and reports
how many files were discovered, how many were processed, how many were
ignored and why. Reporting the counts matters: a summary that says
"0 issues in 0 files" does not demonstrate that any file was linted.

Usage
-----
    py -3 scripts/check-markdown.py
    py -3 scripts/check-markdown.py --list     # print the file list only
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from naabcheck.model import REPO_ROOT  # noqa: E402

#: Directory names that never contain lintable project documentation.
#:
#: ``.github`` is deliberately **not** excluded: the pull request template is
#: project-authored documentation and is linted.
EXCLUDED_DIRS = frozenset(
    {
        ".git",
        ".pytest_cache",
        ".venv",
        "venv",
        "node_modules",
        "site",
        "__pycache__",
    }
)

#: Path prefixes excluded from linting, with the reason for each exclusion.
#:
#: These mirror the ``ignores`` list in ``.markdownlint-cli2.yaml``. The
#: directory-level exclusions are intentional: the fixtures in ``tests/`` are
#: deliberately malformed so that the validator's negative paths can be
#: exercised, and linting them would produce failures that mean nothing.
IGNORED_PREFIXES = {
    "tests/": "test fixtures and test data — deliberately imperfect",
}


def discover(root: Path) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Return the applicable Markdown files and the ignored ones with reasons."""
    applicable: list[Path] = []
    ignored: list[tuple[Path, str]] = []

    for path in sorted(root.rglob("*.md")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(part in EXCLUDED_DIRS for part in relative.parts):
            continue
        prefix = relative.as_posix()
        reason = next(
            (
                text
                for candidate, text in IGNORED_PREFIXES.items()
                if prefix.startswith(candidate)
            ),
            None,
        )
        if reason:
            ignored.append((relative, reason))
        else:
            applicable.append(relative)

    return applicable, ignored


def _find_npx() -> str | None:
    """Return the path to the ``npx`` executable, if one is available."""
    for candidate in ("npx.cmd", "npx"):
        found = shutil.which(candidate)
        if found:
            return found
    # Windows: npm's global directory is often not on PATH.
    appdata = Path.home() / "AppData" / "Roaming" / "npm"
    for candidate in ("npx.cmd", "npx"):
        found = appdata / candidate
        if found.is_file():
            return str(found)
    return None


def main(argv: list[str] | None = None) -> int:
    """Entry point. Returns the process exit code."""
    parser = argparse.ArgumentParser(
        prog="check-markdown.py",
        description="Run the Markdown linter over every applicable file.",
    )
    parser.add_argument(
        "--list", action="store_true", help="print the discovered file list and exit"
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="print the coverage report and exit without running the linter",
    )
    parser.add_argument("--root", type=Path, default=None, help="repository root")
    args = parser.parse_args(argv)

    root = (args.root or REPO_ROOT).resolve()
    applicable, ignored = discover(root)

    discovered = len(applicable) + len(ignored)
    print(f"Markdown files discovered : {discovered}")
    print(f"  applicable for linting : {len(applicable)}")
    print(f"  ignored by policy      : {len(ignored)}")
    for path, reason in ignored:
        print(f"      {path.as_posix()} — {reason}")

    if args.list:
        for path in applicable:
            print(path.as_posix())
        return 0

    if args.report:
        return 0

    if not applicable:
        print("ERROR: no Markdown files were discovered for linting.", file=sys.stderr)
        return 1

    npx = _find_npx()
    if npx is None:
        print(
            "ERROR: markdownlint-cli2 could not be located. Install Node.js and "
            "run 'npx --yes markdownlint-cli2'.",
            file=sys.stderr,
        )
        return 1

    # Run in batches of at most 50 files to stay within OS command-line limits (e.g. Windows 8191-char limit).
    batch_size = 50
    batches = [
        applicable[i : i + batch_size]
        for i in range(0, len(applicable), batch_size)
    ]
    print(
        f"Running: markdownlint-cli2 over {len(applicable)} file(s) in {len(batches)} batch(es)"
    )

    failed = False
    for batch in batches:
        command = [
            npx,
            "--yes",
            "markdownlint-cli2",
            *[path.as_posix() for path in batch],
        ]
        result = subprocess.run(command, cwd=root, check=False)
        if result.returncode != 0:
            failed = True

    if failed:
        print("Markdown lint failed.", file=sys.stderr)
        return 1

    print("Markdown lint passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
