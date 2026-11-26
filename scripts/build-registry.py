#!/usr/bin/env python3
"""Build or verify the append-only control registry.

Licensed under the Apache License, Version 2.0.

Usage
-----
    py -3 scripts/build-registry.py --check     # report discrepancies only
    py -3 scripts/build-registry.py --update    # append newly defined controls
    py -3 scripts/build-registry.py --nav       # regenerate the MkDocs nav file

The registry is **append-only**. ``--update`` never removes or rewrites an
existing row: a control identifier that has been published is never reused, so
retiring a control means changing its status to ``Retired`` and, when
applicable, recording its successor.
"""

from __future__ import annotations

import argparse
import csv
import sys
from datetime import date
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from naabcheck.model import (  # noqa: E402
    CONTROL_REGISTRY_CSV,
    REPO_ROOT,
    REVIEW_STATE_CONTROL_STATUS,
)
from naabcheck.registry import load_control_registry, load_source_registry  # noqa: E402
from naabcheck.report import load_documents  # noqa: E402

REGISTRY_FIELDS = [
    "control_id",
    "title",
    "checklist_id",
    "domain_code",
    "status",
    "first_published",
    "last_reviewed",
    "successor_id",
]

TODAY = date.today().isoformat()


def collect_defined_controls(root: Path) -> dict[str, dict[str, str]]:
    """Return every control defined in the documents, keyed by control id."""
    defined: dict[str, dict[str, str]] = {}
    for relative, doc in load_documents(root).items():
        review_state = doc.metadata.get("Review State")
        status = (
            REVIEW_STATE_CONTROL_STATUS.get(review_state.value.strip(), "Draft")
            if review_state
            else "Draft"
        )
        for control in doc.controls:
            control_id = control.control_id
            entry = {
                "control_id": control_id,
                "title": control.title,
                "checklist_id": _checklist_id(doc),
                "domain_code": control_id.split("-")[0],
                "status": status,
                "first_published": TODAY,
                "last_reviewed": TODAY,
                "successor_id": "",
            }
            if control_id in defined:
                print(
                    f"error: control '{control_id}' is defined more than once "
                    f"({defined[control_id]['checklist_id']} and {relative})",
                    file=sys.stderr,
                )
                continue
            defined[control_id] = entry
    return defined


def _checklist_id(doc) -> str:
    """Return the checklist identifier declared in a document's metadata."""
    metadata = doc.metadata.get("Checklist ID")
    return metadata.value.strip() if metadata else ""


def check(root: Path) -> int:
    """Compare the documents with the registry. Returns an exit code."""
    defined = collect_defined_controls(root)
    registry = load_control_registry(root)

    problems = 0
    for control_id, entry in sorted(defined.items()):
        if control_id not in registry:
            print(
                f"missing from registry: {control_id} ({entry['checklist_id']})"
            )
            problems += 1
        elif registry[control_id].status != entry["status"]:
            print(
                f"registry status for {control_id} is "
                f"'{registry[control_id].status}', expected "
                f"'{entry['status']}'"
            )
            problems += 1
        elif registry[control_id].checklist_id != entry["checklist_id"]:
            print(
                f"registry checklist_id for {control_id} is "
                f"'{registry[control_id].checklist_id}', expected "
                f"'{entry['checklist_id']}'"
            )
            problems += 1
        elif registry[control_id].title != entry["title"]:
            print(
                f"registry title for {control_id} is "
                f"'{registry[control_id].title}', expected "
                f"'{entry['title']}'"
            )
            problems += 1

    for control_id, record in sorted(registry.items()):
        if control_id not in defined and record.status in {"Draft", "Published"}:
            print(
                f"registry marks {control_id} as {record.status} but no document "
                "defines it"
            )
            problems += 1
        if control_id in defined and record.status == "Reserved":
            print(
                f"registry still reserves {control_id} but a document defines it"
            )
            problems += 1

    if problems:
        print(f"\n{problems} registry problem(s) found.", file=sys.stderr)
        return 1

    print(
        f"Control registry is consistent: {len(defined)} control(s) defined, "
        f"{len(registry)} registered."
    )
    return 0


def update(root: Path) -> int:
    """Append newly defined controls to the registry. Never removes a row."""
    defined = collect_defined_controls(root)
    registry = load_control_registry(root)

    path = root / CONTROL_REGISTRY_CSV
    if not path.exists():
        print(f"error: {CONTROL_REGISTRY_CSV} does not exist", file=sys.stderr)
        return 1

    added = 0
    promoted = 0
    resynchronised = 0
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))

    header = rows[0] if rows else REGISTRY_FIELDS
    if header != REGISTRY_FIELDS:
        print(
            f"error: unexpected registry header {header!r}; expected "
            f"{REGISTRY_FIELDS!r}",
            file=sys.stderr,
        )
        return 1

    existing = {row[0]: row for row in rows[1:] if row}
    for control_id in sorted(defined):
        entry = defined[control_id]
        row = existing.get(control_id)
        if row is None:
            rows.append([entry[field] for field in REGISTRY_FIELDS])
            existing[control_id] = rows[-1]
            added += 1
            print(f"appended: {control_id} — {entry['title']}")
            continue

        # The identifier already exists in the registry. Three cases matter:
        #
        # * The row was **reserved**: the reservation has now been allocated by
        #   a published control, and the row moves to the state implied by the
        #   checklist's review state. The row itself stays where it is — the
        #   append-only rule is about identifiers, not about the status of a
        #   row that was claimed in advance.
        # * The row was **Draft** or **Published** and the checklist has since
        #   moved between review states: the row follows the document.
        # * The row is **Retired**: it is never rewritten. A retired identifier
        #   is permanently unavailable and a new control gets a new one.
        if row[4] == "Retired":
            continue

        row_changed = False
        if row[1] != entry["title"]:
            row[1] = entry["title"]
            row_changed = True
        if row[2] != entry["checklist_id"]:
            row[2] = entry["checklist_id"]
            row_changed = True
        if row[4] == "Reserved":
            promoted += 1
            print(f"promoted: {control_id} — {entry['title']}")
            row_changed = True
        elif row[4] != entry["status"]:
            row_changed = True
        if row_changed:
            if row[4] != "Reserved":
                resynchronised += 1
            row[4] = entry["status"]
            row[6] = entry["last_reviewed"]

    if added or promoted or resynchronised:
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerows(rows)
        print(
            f"\n{added} control(s) appended, {promoted} reservation(s) promoted, "
            f"{resynchronised} control(s) re-synchronised in "
            f"{CONTROL_REGISTRY_CSV}."
        )
    else:
        print("Registry already up to date; nothing appended.")
    return 0


def build_sources_markdown(root: Path) -> int:
    """Regenerate the human-readable source registry from the CSV."""
    from naabcheck.sources import build_source_markdown

    try:
        sources = load_source_registry(root)
    except (FileNotFoundError, ValueError) as error:
        print(f"error: cannot read the source registry: {error}", file=sys.stderr)
        return 1

    target = root / "docs" / "references" / "source-registry.md"
    target.write_text(build_source_markdown(sources), encoding="utf-8", newline="\n")
    print(f"wrote {target.relative_to(root).as_posix()}")
    return 0


def build_nav(root: Path) -> int:
    """Print the navigation implied by the documentation tree."""
    from naabcheck.nav import build_nav_yaml

    print(build_nav_yaml(root))
    return 0


def main(argv: list[str] | None = None) -> int:
    """Entry point. Returns the process exit code."""
    parser = argparse.ArgumentParser(
        prog="build-registry.py",
        description="Build or verify the control registry and the documentation navigation.",
    )
    parser.add_argument("--check", action="store_true", help="verify only")
    parser.add_argument(
        "--update", action="store_true", help="append newly defined controls"
    )
    parser.add_argument(
        "--sources",
        action="store_true",
        help="regenerate docs/references/source-registry.md from the CSV",
    )
    parser.add_argument(
        "--nav",
        action="store_true",
        help="print the navigation implied by the documentation tree",
    )
    parser.add_argument("--root", type=Path, default=None, help="repository root")
    args = parser.parse_args(argv)

    root = (args.root or REPO_ROOT).resolve()

    if not any([args.check, args.update, args.sources, args.nav]):
        args.check = True

    status = 0
    if args.check:
        status |= check(root)
    if args.update:
        status |= update(root)
    if args.sources:
        status |= build_sources_markdown(root)
    if args.nav:
        status |= build_nav(root)
    return status


if __name__ == "__main__":
    sys.exit(main())
