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
import re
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

    # Case-insensitive extension match: ``NOTES.MD`` is Markdown a
    # reader (and GitHub) will render, so a ``*.md`` glob that misses
    # it on a case-sensitive filesystem is a lint-coverage hole.
    candidates = sorted(
        (
            path
            for path in root.rglob("*")
            if path.suffix.lower() == ".md"
            and (path.is_file() or path.is_symlink())
        ),
        key=lambda path: path.as_posix(),
    )
    for path in candidates:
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
        elif path.is_symlink() and not path.exists():
            # A dangling symlink in lintable territory is a broken file
            # a reader cannot open. It is accounted for here with its
            # reason, and main() fails on it: "ignored by policy" must
            # not become a way for a broken document to pass the gate.
            ignored.append((relative, BROKEN_SYMLINK_REASON))
        elif path.is_file():
            applicable.append(relative)

    return applicable, ignored


#: Reason recorded for a dangling Markdown symlink; main() treats any
#: such entry as a failure rather than a policy exclusion.
BROKEN_SYMLINK_REASON = "broken symlink (target missing)"


def _glob_escape(path: str) -> str:
    """Escape glob metacharacters in a file path for markdownlint-cli2.

    cli2 interprets every argument as a glob pattern, so a file named
    ``#hash.md`` is read as a comment/pattern and silently skipped, and
    ``[draft].md`` matches a character class instead of itself.
    Backslash-escaping the micromatch metacharacters makes each
    argument match exactly the one file it names.
    """
    escaped = re.sub(r"([\\*?{}\[\]()!#])", r"\\\1", path)
    # A leading dash would be parsed as a cli2 option, not a file.
    return f"./{escaped}" if escaped.startswith("-") else escaped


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

    broken = [path for path, reason in ignored if reason == BROKEN_SYMLINK_REASON]
    if broken:
        for path in broken:
            print(
                f"ERROR: {path.as_posix()} is a broken symlink "
                "(target missing); fix or remove it.",
                file=sys.stderr,
            )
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
    linted_total = 0
    for batch in batches:
        command = [
            npx,
            "--yes",
            MARKDOWNLINT_PACKAGE,
            *[_glob_escape(path.as_posix()) for path in batch],
        ]
        try:
            result = subprocess.run(
                command,
                cwd=root,
                check=False,
                timeout=600,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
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
        if result.stdout:
            print(result.stdout, end="" if result.stdout.endswith("\n") else "\n")
        if result.stderr:
            print(
                result.stderr,
                end="" if result.stderr.endswith("\n") else "\n",
                file=sys.stderr,
            )
        # cli2 reports "Linting: N file(s)" per run. Verify it against
        # the batch size: a glob that silently matched nothing (the
        # `#hash.md` failure mode) exits 0 having linted fewer files
        # than were applicable, and only this count exposes it.
        counts = re.findall(
            r"^Linting:\s*(\d+)\s+file", result.stdout + result.stderr, re.MULTILINE
        )
        if len(counts) != 1:
            print(
                "ERROR: could not parse markdownlint-cli2 'Linting: N "
                "file(s)' output; cannot verify lint coverage.",
                file=sys.stderr,
            )
            failed = True
        else:
            linted_total += int(counts[0])
            if int(counts[0]) != len(batch):
                print(
                    f"ERROR: markdownlint-cli2 linted {counts[0]} file(s) "
                    f"in a batch of {len(batch)}; some files were "
                    "silently skipped.",
                    file=sys.stderr,
                )
                failed = True
        if result.returncode != 0:
            failed = True

    if not failed and linted_total != len(applicable):
        print(
            f"ERROR: markdownlint-cli2 linted {linted_total} file(s) in "
            f"total, expected {len(applicable)}.",
            file=sys.stderr,
        )
        failed = True

    if failed:
        print("Markdown lint failed.", file=sys.stderr)
        return 1

    print("Markdown lint passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
