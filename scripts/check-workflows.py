#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Validate the GitHub Actions workflow files.

Licensed under the Apache License, Version 2.0.

Checks that every workflow parses, declares the required keys, keeps the
top-level permissions at exactly ``contents: read``, requests only allow-listed
permissions at the job level, and pins every third-party action to a commit SHA.

Usage
-----
    py -3 scripts/check-workflows.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from naabcheck.model import REPO_ROOT  # noqa: E402
from naabcheck.workflows import check_workflows  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    """Entry point. Returns the process exit code."""
    parser = argparse.ArgumentParser(
        prog="check-workflows.py",
        description="Validate the GitHub Actions workflow files.",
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
    problems = check_workflows(root)

    if problems:
        for problem in problems:
            print(f"ERROR: {problem}", file=sys.stderr)
        print(f"\n{len(problems)} workflow problem(s) found.", file=sys.stderr)
        return 1

    print("All workflow files are valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
