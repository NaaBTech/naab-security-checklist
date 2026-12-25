#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Build or verify the append-only control registry.

Licensed under the Apache License, Version 2.0.

Usage
-----
    py -3 scripts/build-registry.py --check     # report discrepancies only
    py -3 scripts/build-registry.py --update    # append newly defined controls
    py -3 scripts/build-registry.py --nav       # regenerate the MkDocs nav file

The registry is **append-only** with respect to identifiers: ``--update``
never removes a row and never reuses an identifier, so retiring a control
means changing its status to ``Retired`` and, when applicable, recording its
successor. The descriptive columns (title, checklist, domain code) are
re-synchronised from the defining documents. Dates are history, not
descriptive data: an existing row's ``first_published`` is never rewritten
(the one exception is a ``Reserved`` row being promoted, whose
``first_published`` becomes the defining document's ``Created`` date), and
``last_reviewed`` only ever moves **forward**, to a valid ``Last Reviewed``
date from the defining document. ``--update`` validates its inputs first
and writes nothing when any document that defines controls is ambiguous
(missing checklist ID / review state, malformed or future dates, duplicate
definitions, retired-but-still-defined controls, unreadable files).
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
    ALLOWED_CONTROL_STATUSES,
    CHECKLIST_ID_RE,
    CHECKLIST_STATUS_REVIEW_STATES,
    CONTROL_ID_RE,
    CONTROL_REGISTRY_CSV,
    DOMAIN_CODES,
    REPO_ROOT,
    REVIEW_STATE_CONTROL_STATUS,
)
from naabcheck.registry import (  # noqa: E402
    load_control_registry,
    load_source_registry,
    successor_cycle_ids,
)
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


def _metadata_value(doc, key: str) -> str:
    """Return a stripped metadata value, or an empty string when absent."""
    field = doc.metadata.get(key)
    return field.value.strip() if field else ""


def _valid_iso_date(value: str) -> date | None:
    """Return the parsed ``YYYY-MM-DD`` date, or ``None`` when malformed."""
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return None
    # fromisoformat also accepts the basic ``YYYYMMDD`` form; the registry
    # and checklist metadata use the extended form only.
    if parsed.isoformat() != value:
        return None
    return parsed


def _document_date(
    doc, key: str, relative: str, errors: list[str]
) -> date | None:
    """Return a valid, non-future metadata date, recording any problem.

    An absent value yields ``None`` without an error (callers decide the
    fallback); a present-but-malformed or future value is an error so it
    can never flow silently into the registry.
    """
    raw = _metadata_value(doc, key)
    if not raw:
        return None
    parsed = _valid_iso_date(raw)
    if parsed is None:
        errors.append(
            f"{relative}: {key} metadata '{raw}' is not a YYYY-MM-DD date"
        )
        return None
    if parsed.isoformat() > TODAY:
        errors.append(
            f"{relative}: {key} metadata '{raw}' is in the future"
        )
        return None
    return parsed


def collect_defined_controls_with_errors(
    root: Path,
) -> tuple[dict[str, dict[str, str]], list[str], list[str]]:
    """Return ``(defined, duplicates, errors)`` for the documents' controls.

    ``defined`` maps control id to its registry entry. A control defined
    more than once is listed in ``duplicates`` (and kept once in
    ``defined``) so callers can fail instead of silently proceeding.
    ``errors`` collects every ambiguity that must stop a registry write:
    unreadable files, controls defined without a checklist ID, a missing
    or unrecognised review state, and malformed/future document dates.

    Dates for a **new** row come from the defining checklist's ``Created`` /
    ``Last Reviewed`` metadata when valid (falling back to today when a
    document omits them — the validator requires both on real checklists,
    so the fallback only guards standalone ``--update`` runs). Existing
    rows are **not** re-dated from these values; see the module docstring.
    The valid document dates are also kept on the entry under
    ``doc_created`` / ``doc_last_reviewed`` for the update logic.
    """
    defined: dict[str, dict[str, str]] = {}
    duplicates: list[str] = []
    errors: list[str] = []
    unreadable: list[str] = []
    for relative, doc in sorted(load_documents(root, unreadable).items()):
        if not doc.controls:
            continue
        checklist_id = _checklist_id(doc)
        if not checklist_id:
            errors.append(
                f"{relative}: defines controls but has no Checklist ID "
                "metadata; refusing to collect them with a blank checklist_id"
            )
            continue
        if not CHECKLIST_ID_RE.match(checklist_id):
            errors.append(
                f"{relative}: Checklist ID metadata '{checklist_id}' is "
                "malformed (expected DOMAIN-TOPIC); refusing to register "
                "its controls under an invalid checklist identifier"
            )
            continue
        if checklist_id.split("-", 1)[0] not in DOMAIN_CODES:
            errors.append(
                f"{relative}: Checklist ID metadata '{checklist_id}' uses "
                "an unknown domain code; refusing to register its controls"
            )
            continue
        review_state = _metadata_value(doc, "Review State")
        status = REVIEW_STATE_CONTROL_STATUS.get(review_state)
        if status is None:
            errors.append(
                f"{relative}: Review State metadata '{review_state}' is "
                "missing or unrecognised; refusing to guess a registry "
                "status for its controls"
            )
            continue
        # Mirror the validator: the document Status must be consistent
        # with its Review State, or --update would append rows the
        # validator then rejects.
        doc_status = _metadata_value(doc, "Status")
        if not doc_status:
            errors.append(
                f"{relative}: defines controls but has no Status metadata; "
                "refusing to collect them"
            )
            continue
        if review_state not in CHECKLIST_STATUS_REVIEW_STATES.get(doc_status, ()):
            errors.append(
                f"{relative}: Status '{doc_status}' is inconsistent with "
                f"Review State '{review_state}'; refusing to collect its "
                "controls"
            )
            continue
        created_date = _document_date(doc, "Created", relative, errors)
        reviewed_date = _document_date(doc, "Last Reviewed", relative, errors)
        created = created_date.isoformat() if created_date else TODAY
        if reviewed_date is not None and reviewed_date.isoformat() >= created:
            last_reviewed = reviewed_date.isoformat()
        else:
            last_reviewed = created
        for control in doc.controls:
            control_id = control.control_id
            entry = {
                "control_id": control_id,
                "title": control.title,
                "checklist_id": checklist_id,
                "domain_code": control_id.split("-")[0],
                "status": status,
                "first_published": created,
                "last_reviewed": last_reviewed,
                "successor_id": "",
                "doc_created": created,
                "doc_last_reviewed": (
                    reviewed_date.isoformat() if reviewed_date else ""
                ),
            }
            if control_id in defined:
                duplicates.append(control_id)
                print(
                    f"error: control '{control_id}' is defined more than once "
                    f"({defined[control_id]['checklist_id']} and {relative})",
                    file=sys.stderr,
                )
                continue
            defined[control_id] = entry
    for problem in unreadable:
        errors.append(f"unreadable document: {problem}")
    return defined, duplicates, errors


def collect_defined_controls(root: Path) -> dict[str, dict[str, str]]:
    """Return every control defined in the documents, keyed by control id."""
    defined, _duplicates, _errors = collect_defined_controls_with_errors(root)
    return defined


def _checklist_id(doc) -> str:
    """Return the checklist identifier declared in a document's metadata."""
    metadata = doc.metadata.get("Checklist ID")
    return metadata.value.strip() if metadata else ""


def check(root: Path) -> int:
    """Compare the documents with the registry. Returns an exit code."""
    defined, duplicates, errors = collect_defined_controls_with_errors(root)
    try:
        registry = load_control_registry(root)
    except (FileNotFoundError, ValueError, OSError) as error:
        print(f"error: cannot read the control registry: {error}", file=sys.stderr)
        return 1

    problems = len(duplicates)
    for problem in errors:
        print(f"error: {problem}", file=sys.stderr)
        problems += 1
    for control_id, entry in sorted(defined.items()):
        record = registry.get(control_id)
        if record is None:
            print(
                f"missing from registry: {control_id} ({entry['checklist_id']})"
            )
            problems += 1
            continue
        # Every field is compared independently: an if/elif chain would
        # mask all but the first mismatch per control, forcing a
        # fix-one-rerun-fix-next loop, and would let domain/date drift
        # pass here while failing in the validator (or vice versa).
        if record.status == "Retired":
            print(
                f"control {control_id} is registered as Retired but is still "
                "defined in a document; remove the definition or un-retire "
                "the registry row"
            )
            problems += 1
        elif record.status != entry["status"]:
            print(
                f"registry status for {control_id} is "
                f"'{record.status}', expected '{entry['status']}'"
            )
            problems += 1
        if record.checklist_id != entry["checklist_id"]:
            print(
                f"registry checklist_id for {control_id} is "
                f"'{record.checklist_id}', expected "
                f"'{entry['checklist_id']}'"
            )
            problems += 1
        if record.domain_code != entry["domain_code"]:
            print(
                f"registry domain_code for {control_id} is "
                f"'{record.domain_code}', expected '{entry['domain_code']}'"
            )
            problems += 1
        if record.title != entry["title"]:
            print(
                f"registry title for {control_id} is "
                f"'{record.title}', expected '{entry['title']}'"
            )
            problems += 1
        first = _valid_iso_date(record.first_published)
        last = _valid_iso_date(record.last_reviewed)
        if first is None or last is None:
            print(
                f"registry dates for {control_id} are malformed "
                f"(first_published='{record.first_published}', "
                f"last_reviewed='{record.last_reviewed}'); expected "
                "YYYY-MM-DD"
            )
            problems += 1
        elif last < first:
            print(
                f"registry dates for {control_id} move backwards "
                f"(last_reviewed {record.last_reviewed} precedes "
                f"first_published {record.first_published})"
            )
            problems += 1

    for control_id, record in sorted(registry.items()):
        # A Reserved-but-defined control is already reported above as a
        # status mismatch; do not count it a second time here.
        if control_id not in defined and record.status in {"Draft", "Published"}:
            print(
                f"registry marks {control_id} as {record.status} but no document "
                "defines it"
            )
            problems += 1
        if record.successor_id and record.successor_id not in registry:
            print(
                f"registry successor for {control_id} is "
                f"'{record.successor_id}', which is not in the registry"
            )
            problems += 1
        if record.successor_id == control_id:
            print(
                f"registry successor for {control_id} is the control itself"
            )
            problems += 1
        # Orphan rows (Reserved allocations, retirements) get the same
        # integrity checks as defined rows; otherwise --check and the
        # validator disagree on bogus Reserved rows. Defined rows were
        # already checked field-by-field above, so they are skipped here
        # to avoid duplicate reports.
        if control_id in defined:
            continue
        if not CONTROL_ID_RE.match(control_id) or (
            control_id.split("-", 1)[0] not in DOMAIN_CODES
        ):
            print(
                f"registry control_id '{control_id}' is not a valid control "
                "identifier (expected DOMAIN-TOPIC-NNN with a known domain code)"
            )
            problems += 1
        if record.status not in ALLOWED_CONTROL_STATUSES:
            print(
                f"registry status for {control_id} is '{record.status}', "
                f"expected one of {', '.join(ALLOWED_CONTROL_STATUSES)}"
            )
            problems += 1
        orphan_first = _valid_iso_date(record.first_published)
        orphan_last = _valid_iso_date(record.last_reviewed)
        if orphan_first is None or orphan_last is None or orphan_last < orphan_first:
            print(
                f"registry dates for {control_id} are malformed or move "
                f"backwards (first_published='{record.first_published}', "
                f"last_reviewed='{record.last_reviewed}')"
            )
            problems += 1
        if record.domain_code != control_id.split("-", 1)[0]:
            print(
                f"registry domain_code for {control_id} is "
                f"'{record.domain_code}', expected "
                f"'{control_id.split('-', 1)[0]}'"
            )
            problems += 1

    for control_id in sorted(successor_cycle_ids(registry)):
        print(
            f"registry successor for {control_id} is part of a successor cycle"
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
    path = root / CONTROL_REGISTRY_CSV
    if not path.exists():
        print(f"error: {CONTROL_REGISTRY_CSV} does not exist", file=sys.stderr)
        return 1

    defined, duplicates, errors = collect_defined_controls_with_errors(root)
    if duplicates:
        print(
            f"error: {len(duplicates)} control(s) are defined more than once; "
            "fix the documents before updating the registry",
            file=sys.stderr,
        )
        return 1
    if errors:
        for problem in errors:
            print(f"error: {problem}", file=sys.stderr)
        print(
            "error: ambiguous documents; fix them before updating the "
            "registry (nothing was written)",
            file=sys.stderr,
        )
        return 1

    try:
        loaded_registry = load_control_registry(root)
    except (FileNotFoundError, ValueError, OSError) as error:
        print(f"error: cannot read the control registry: {error}", file=sys.stderr)
        return 1

    added = 0
    promoted = 0
    resynchronised = 0
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.reader(handle))
    except OSError as error:
        print(f"error: cannot read the control registry: {error}", file=sys.stderr)
        return 1

    header = rows[0] if rows else REGISTRY_FIELDS
    if header != REGISTRY_FIELDS:
        print(
            f"error: unexpected registry header {header!r}; expected "
            f"{REGISTRY_FIELDS!r}",
            file=sys.stderr,
        )
        return 1

    for line_number, row in enumerate(rows[1:], start=2):
        if row and len(row) != len(header):
            print(
                f"error: registry row {line_number} has {len(row)} field(s); "
                f"expected {len(header)}",
                file=sys.stderr,
            )
            return 1
        if row and row[0] != row[0].strip():
            # The loader strips values, so a whitespace-padded ID loads
            # fine there but would be keyed unstripped in this raw re-read
            # — appending then writes a duplicate the loader rejects.
            print(
                f"error: registry row {line_number} control_id {row[0]!r} "
                "has surrounding whitespace; fix the CSV row (nothing was written)",
                file=sys.stderr,
            )
            return 1

    cycle_ids = successor_cycle_ids(loaded_registry)
    if cycle_ids:
        for control_id in sorted(cycle_ids):
            print(
                f"error: control '{control_id}' is part of a successor cycle "
                "in the registry (nothing was written)",
                file=sys.stderr,
            )
        return 1

    existing: dict[str, list[str]] = {}
    for row in rows[1:]:
        if not row:
            continue
        if row[0] in existing:
            print(
                f"error: control '{row[0]}' appears more than once in the "
                "registry; the append-only registry must hold one row per "
                "identifier",
                file=sys.stderr,
            )
            return 1
        existing[row[0]] = row

    # An unrecognised registry status aborts before anything is written:
    # silently "repairing" it to the document-implied status would hide
    # registry corruption (and bypass the retired prescan below, which
    # matches the exact status string).
    invalid_status_ids = [
        row[0]
        for row in rows[1:]
        if row and len(row) == len(header) and row[4] not in ALLOWED_CONTROL_STATUSES
    ]
    if invalid_status_ids:
        for control_id in invalid_status_ids:
            print(
                f"error: control '{control_id}' has an invalid registry "
                f"status '{existing[control_id][4]}'; allowed values are "
                f"{', '.join(ALLOWED_CONTROL_STATUSES)} (nothing was written)",
                file=sys.stderr,
            )
        return 1

    # Dangling or self successors in existing rows abort the update:
    # silently preserving them would exit 0 while the validator fails.
    # Successors may legitimately point at controls appended in this
    # same run, so the known set is existing rows plus defined controls.
    known_ids = set(existing) | set(defined)
    bad_successor_rows = [
        row
        for row in rows[1:]
        if row
        and len(row) == len(header)
        and row[7]
        and (row[7] == row[0] or row[7] not in known_ids)
    ]
    if bad_successor_rows:
        for row in bad_successor_rows:
            print(
                f"error: control '{row[0]}' names successor '{row[7]}', "
                "which is itself or not in the registry (nothing was written)",
                file=sys.stderr,
            )
        return 1

    # A retired control that is still defined aborts the whole update
    # before anything is written: partially applying the other changes
    # and then failing would leave the file changed under a non-zero
    # exit code that automation reads as "nothing happened".
    retired_defined_ids = [
        control_id
        for control_id in sorted(defined)
        if control_id in existing and existing[control_id][4] == "Retired"
    ]
    if retired_defined_ids:
        for control_id in retired_defined_ids:
            print(
                f"error: control '{control_id}' is registered as Retired but "
                "is still defined in a document; remove the definition or "
                "un-retire the registry row (nothing was written)",
                file=sys.stderr,
            )
        return 1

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
        # * The row is **Retired**: handled by the pre-scan above — the
        #   update aborts before writing anything.
        row_changed = False
        if row[1] != entry["title"]:
            row[1] = entry["title"]
            row_changed = True
        if row[2] != entry["checklist_id"]:
            row[2] = entry["checklist_id"]
            row_changed = True
        if row[3] != entry["domain_code"]:
            row[3] = entry["domain_code"]
            row_changed = True
        # Dates are history. `first_published` of an existing row is never
        # rewritten from document metadata — editing a checklist's
        # `Created` date must not falsify every control's publication
        # date. The single exception is promotion of a Reserved row,
        # whose original value was only an allocation date: it becomes
        # the defining document's `Created` date. A malformed existing
        # value is repaired from the document; a valid one is preserved.
        if row[4] == "Reserved":
            if row[5] != entry["doc_created"]:
                row[5] = entry["doc_created"]
                row_changed = True
        elif _valid_iso_date(row[5]) is None and row[5] != entry["first_published"]:
            row[5] = entry["first_published"]
            row_changed = True
        # `last_reviewed` only moves forward, and only to a valid
        # document date — never backwards.
        candidate = entry["doc_last_reviewed"]
        if candidate and (
            _valid_iso_date(row[6]) is None or candidate > row[6]
        ):
            row[6] = candidate
            row_changed = True
        if _valid_iso_date(row[6]) is None:
            row[6] = entry["last_reviewed"]
            row_changed = True
        if (
            _valid_iso_date(row[5]) is not None
            and _valid_iso_date(row[6]) is not None
            and row[6] < row[5]
        ):
            row[6] = row[5]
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

    if added or promoted or resynchronised:
        # Write atomically: a crash mid-write must not truncate the
        # append-only registry.
        import tempfile

        temporary = ""
        try:
            fd, temporary = tempfile.mkstemp(
                dir=str(path.parent), prefix=".control-registry-", suffix=".tmp"
            )
            with open(fd, "w", encoding="utf-8", newline="") as handle:
                writer = csv.writer(handle, lineterminator="\n")
                writer.writerows(rows)
            Path(temporary).replace(path)
        except OSError as error:
            if temporary:
                Path(temporary).unlink(missing_ok=True)
            print(
                f"error: cannot write the registry ({error}); "
                "nothing was changed",
                file=sys.stderr,
            )
            return 1
        except BaseException:
            if temporary:
                Path(temporary).unlink(missing_ok=True)
            raise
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
    except (FileNotFoundError, ValueError, OSError) as error:
        print(f"error: cannot read the source registry: {error}", file=sys.stderr)
        return 1

    target = root / "docs" / "references" / "source-registry.md"
    content = build_source_markdown(sources)
    # Atomic write, matching the control-registry update: a crash or a
    # locked destination must not truncate the generated file.
    import tempfile

    try:
        fd, temporary = tempfile.mkstemp(
            dir=str(target.parent), prefix=".source-registry-", suffix=".tmp"
        )
        committed = False
        try:
            with open(fd, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(content)
            Path(temporary).replace(target)
            committed = True
        finally:
            if not committed:
                Path(temporary).unlink(missing_ok=True)
    except OSError as error:
        print(f"error: cannot write {target}: {error}", file=sys.stderr)
        return 1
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

    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):  # pragma: no cover - platform dependent
                pass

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
