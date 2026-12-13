#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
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

#: The exact linter package executed via ``npx``. Pinning matters: an
#: unpinned ``markdownlint-cli2`` floats to whatever is latest on the day,
#: so local and CI results drift apart silently.
MARKDOWNLINT_PACKAGE = "markdownlint-cli2@0.24.2"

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
        if path.is_symlink() and not path.exists():
            # A dangling symlink is a broken file a reader cannot open;
            # account for it explicitly instead of silently skipping it.
            ignored.append(
                (path.relative_to(root), "broken symlink (target missing)")
            )
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(part in EXCLUDED_DIRS for part in relative.parts):
            # Counted as ignored (with the reason) rather than dropped, so
            # the discovered total accounts for every Markdown file.
            ignored.append((relative, "inside an excluded directory (build/cache)"))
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
    if sys.platform != "win32":
        return None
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

    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):  # pragma: no cover - platform dependent
                pass

    root = (args.root or REPO_ROOT).resolve()
    applicable, ignored = discover(root)

    discovered = len(applicable) + len(ignored)
    print(f"Markdown files discovered : {discovered}")
    print(f"  applicable for linting : {len(applicable)}")
    print(f"  ignored by policy      : {len(ignored)}")
    for path, reason in ignored:
        print(f"      {path.as_posix()} — {reason}")

    # An empty discovery is a failure in every mode: --list/--report on
    # an empty tree must not report success for a lint run that would
    # lint nothing.
    if not applicable:
        print("ERROR: no Markdown files were discovered for linting.", file=sys.stderr)
        return 1

    if args.list:
        for path in applicable:
            print(path.as_posix())
        return 0

    if args.report:
        return 0

    npx = _find_npx()
    if npx is None:
        print(
            "ERROR: markdownlint-cli2 could not be located. Install Node.js and "
            f"run 'npx --yes {MARKDOWNLINT_PACKAGE}'.",
            file=sys.stderr,
        )
        return 1

    # Batch by cumulative path length (and count) to stay within OS
    # command-line limits (e.g. the Windows 8191-character limit), which a
    # fixed file count cannot guarantee for long paths.
    batches: list[list[Path]] = []
    current: list[Path] = []
    current_length = 0
    for path in applicable:
        length = len(path.as_posix()) + 1
        if current and (len(current) >= 50 or current_length + length > 4000):
            batches.append(current)
            current = []
            current_length = 0
        current.append(path)
        current_length += length
    if current:
        batches.append(current)
    print(
        f"Running: markdownlint-cli2 over {len(applicable)} file(s) in {len(batches)} batch(es)"
    )

    failed = False
    for batch in batches:
        command = [
            npx,
            "--yes",
            MARKDOWNLINT_PACKAGE,
            *[path.as_posix() for path in batch],
        ]
        try:
            result = subprocess.run(command, cwd=root, check=False, timeout=600)
        except subprocess.TimeoutExpired:
            print("ERROR: markdownlint-cli2 timed out after 600 seconds.", file=sys.stderr)
            failed = True
            # Abort remaining batches: continuing would multiply the
            # timeout by the batch count (potentially ~70 minutes).
            break
        except OSError as error:
            # e.g. the batch still exceeds the OS command-line limit, or
            # the npx executable vanished between lookup and launch.
            print(f"ERROR: cannot run markdownlint-cli2: {error}", file=sys.stderr)
            failed = True
            continue
        if result.returncode != 0:
            failed = True

    if failed:
        print("Markdown lint failed.", file=sys.stderr)
        return 1

    print("Markdown lint passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
