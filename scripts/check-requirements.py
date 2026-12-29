#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Verify that the requirements lock files match the direct pins.

Licensed under the Apache License, Version 2.0.

CI installs from the hash-locked files (``requirements-dev.lock`` and
``requirements-audit.lock``), while Dependabot's pip ecosystem bumps the
direct pins in ``requirements-dev.txt`` / ``requirements-audit.txt``. Without
a drift check, a Dependabot pull request can change a ``.txt`` pin while CI
keeps installing the old locked version, so the bump is merged but never
actually tested or deployed.

This check fails when:

* a direct pin in a ``.txt`` file is missing from, or differs in, its
  ``.lock`` file (the lock must be regenerated in the same pull request);
* a ``.txt`` file uses a specifier other than an exact ``==`` pin;
* a ``.lock`` entry is not an exact ``==`` pin or carries no
  ``--hash=sha256:...`` hash.

Usage
-----
    py -3 scripts/check-requirements.py
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

#: (direct pins, lock file) pairs, relative to the repository root.
REQUIREMENT_PAIRS = (
    ("requirements-dev.txt", "requirements-dev.lock"),
    ("requirements-audit.txt", "requirements-audit.lock"),
)

_NAME_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?$")
_REQUIREMENT_RE = re.compile(
    r"^(?P<name>[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)"
    r"(?:\[(?P<extras>[^\]]*)\])?"
    r"\s*(?P<specifier>.*)$"
)
_HASH_RE = re.compile(r"--hash=sha256:[0-9a-fA-F]{64}\b")


@dataclass(frozen=True)
class Pin:
    """One exact-pinned requirement."""

    name: str  # as written
    version: str
    line: int
    hashed: bool


def normalize_name(name: str) -> str:
    """Return the PEP 503 normalized distribution name."""
    return re.sub(r"[-_.]+", "-", name).lower()


def _normalize_version(version: str) -> str:
    """Normalize a version for comparison (trailing zero segments ignored)."""
    text = version.strip().lower().replace("_", "-")
    parts = text.split(".")
    while len(parts) > 1 and parts[-1] == "0":
        parts.pop()
    return ".".join(parts)


def _logical_lines(text: str) -> list[tuple[int, str]]:
    """Join backslash-continued lines, keeping the first line number."""
    logical: list[tuple[int, str]] = []
    buffer = ""
    start = 1
    for number, raw in enumerate(text.splitlines(), start=1):
        if not buffer:
            start = number
        stripped = raw.rstrip()
        if stripped.endswith("\\"):
            buffer += stripped[:-1] + " "
            continue
        buffer += stripped
        logical.append((start, buffer))
        buffer = ""
    if buffer:
        logical.append((start, buffer))
    return logical


def parse_requirements(
    text: str, source: str, *, require_hashes: bool
) -> tuple[dict[str, Pin], list[str]]:
    """Parse exact pins from requirements-file *text*.

    Returns ``(pins, problems)`` where *pins* maps PEP 503 normalized names
    to :class:`Pin`. Anything that is not a plain exact ``==`` pin (a range
    specifier, a direct URL reference, an option line such as ``-r``) is a
    problem, as is an unhashed entry when *require_hashes* is set.
    """
    pins: dict[str, Pin] = {}
    problems: list[str] = []
    for line_number, logical in _logical_lines(text):
        # Strip comments: a '#' preceded by whitespace (or at line start)
        # begins a comment in requirements files.
        entry = re.split(r"(?:^|\s)#", logical, maxsplit=1)[0].strip()
        if not entry:
            continue
        where = f"{source}:{line_number}"
        if entry.startswith("-"):
            problems.append(
                f"{where}: option lines are not allowed here: {entry!r}"
            )
            continue
        # Hash options may follow an environment marker on the same
        # logical line, so look for them before splitting the marker off.
        hashed = bool(_HASH_RE.search(entry))
        # Environment markers do not change which version is pinned.
        requirement = entry.split(";", 1)[0].strip()
        # Hash options belong to the entry but are not part of the pin.
        requirement = re.sub(r"--hash=\S+", "", requirement).strip()
        match = _REQUIREMENT_RE.match(requirement)
        if match is None or not _NAME_RE.match(match.group("name")):
            problems.append(f"{where}: cannot parse requirement: {entry!r}")
            continue
        name = match.group("name")
        specifier = match.group("specifier").strip()
        if not specifier.startswith("==") or specifier.startswith("==="):
            problems.append(
                f"{where}: {name} must be exact-pinned with '==', "
                f"found {specifier or '(no specifier)'!r}"
            )
            continue
        version = specifier[2:].strip()
        if not version or any(char in version for char in ",<>!~=@ \t"):
            problems.append(
                f"{where}: {name} must be a single exact '==' pin, "
                f"found {specifier!r}"
            )
            continue
        if require_hashes and not hashed:
            problems.append(
                f"{where}: {name}=={version} has no --hash=sha256:... entry; "
                "regenerate the lock with pip-compile --generate-hashes"
            )
        key = normalize_name(name)
        if key in pins:
            problems.append(
                f"{where}: duplicate pin for {name} "
                f"(first pinned at {source}:{pins[key].line})"
            )
            continue
        pins[key] = Pin(name=name, version=version, line=line_number, hashed=hashed)
    return pins, problems


def check_pair(direct_path: Path, lock_path: Path) -> list[str]:
    """Return drift problems between one ``.txt``/``.lock`` pair."""
    problems: list[str] = []
    for path in (direct_path, lock_path):
        if not path.is_file():
            problems.append(f"{path.name}: file not found")
    if problems:
        return problems
    try:
        direct_text = direct_path.read_text(encoding="utf-8")
        lock_text = lock_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        return [f"cannot read requirements files: {error}"]

    direct, direct_problems = parse_requirements(
        direct_text, direct_path.name, require_hashes=False
    )
    locked, lock_problems = parse_requirements(
        lock_text, lock_path.name, require_hashes=True
    )
    problems.extend(direct_problems)
    problems.extend(lock_problems)
    if not direct and not direct_problems:
        problems.append(f"{direct_path.name}: no direct pins found")
    if not locked and not lock_problems:
        problems.append(f"{lock_path.name}: no locked pins found")

    for key, pin in sorted(direct.items()):
        locked_pin = locked.get(key)
        if locked_pin is None:
            problems.append(
                f"{direct_path.name}:{pin.line}: {pin.name}=={pin.version} "
                f"is missing from {lock_path.name}; regenerate the lock "
                "in the same change"
            )
        elif _normalize_version(locked_pin.version) != _normalize_version(pin.version):
            problems.append(
                f"{direct_path.name}:{pin.line}: {pin.name}=={pin.version} "
                f"does not match {lock_path.name}:{locked_pin.line} "
                f"({locked_pin.name}=={locked_pin.version}); regenerate "
                "the lock in the same change"
            )
    return problems


def check_requirements(root: Path) -> list[str]:
    """Return drift problems for every requirements pair under *root*."""
    problems: list[str] = []
    for direct_name, lock_name in REQUIREMENT_PAIRS:
        problems.extend(check_pair(root / direct_name, root / lock_name))
    return problems


def main(argv: list[str] | None = None) -> int:
    """Entry point. Returns the process exit code."""
    parser = argparse.ArgumentParser(
        prog="check-requirements.py",
        description="Verify requirements lock files match the direct pins.",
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

    root = (args.root or Path(__file__).resolve().parents[1]).resolve()
    problems = check_requirements(root)
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}", file=sys.stderr)
        print(f"\n{len(problems)} requirements problem(s) found.", file=sys.stderr)
        return 1

    print("Requirements lock files match the direct pins.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
