#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Verify that the MkDocs navigation matches the documentation tree.

Licensed under the Apache License, Version 2.0.

MkDocs 1.6 does not support ``!include`` for the ``nav`` key, so the navigation is
written directly in ``mkdocs.yml``. This script is the guard against drift: it
compares the declared navigation with the files that actually exist, and it fails
when a document is missing from the navigation or a navigation entry points at
nothing.

Usage
-----
    py -3 scripts/build-nav.py --check     # verify the navigation (CI)
    py -3 scripts/build-nav.py --print     # print the expected navigation
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from naabcheck.model import REPO_ROOT  # noqa: E402

DOCS_DIRNAME = "docs"
MKDOCS_CONFIG = "mkdocs.yml"


def print_expected(root: Path) -> int:
    """Print the navigation the documentation tree implies."""
    from naabcheck.nav import build_nav_yaml

    print(build_nav_yaml(root))
    return 0


def check(root: Path) -> int:
    """Compare the declared navigation with the documentation tree."""
    from naabcheck.nav import navigation_problems

    problems = navigation_problems(root)

    if problems:
        for problem in problems:
            print(f"ERROR: {problem}", file=sys.stderr)
        print(
            f"\n{len(problems)} navigation problem(s) found. Add the missing "
            "entries to 'nav' in mkdocs.yml, or list them under 'not_in_nav'.",
            file=sys.stderr,
        )
        return 1

    docs_dir = root / DOCS_DIRNAME
    document_count = len(list(docs_dir.rglob("*.md")))
    print(f"Navigation is consistent with {document_count} documents.")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Entry point. Returns the process exit code."""
    parser = argparse.ArgumentParser(
        prog="build-nav.py",
        description="Verify that the MkDocs navigation matches the documentation tree.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check", action="store_true", help="verify the navigation (default)"
    )
    mode.add_argument(
        "--print",
        dest="print_expected",
        action="store_true",
        help="print the navigation implied by the documentation tree",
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

    if args.print_expected:
        return print_expected(root)
    return check(root)


if __name__ == "__main__":
    sys.exit(main())
