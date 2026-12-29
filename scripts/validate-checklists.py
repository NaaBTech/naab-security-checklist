#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Validate the NaaB Security Checklist repository.

Licensed under the Apache License, Version 2.0. See ``LICENSE`` in the
repository root and ``NOTICE`` for attribution requirements.

Usage
-----
    py -3 scripts/validate-checklists.py            # Windows (this repository)
    python3 scripts/validate-checklists.py          # Linux / macOS
    py -3 scripts/validate-checklists.py --strict   # treat warnings as errors

The validator exits with status ``0`` when the repository is valid and with a
non-zero status when one or more errors were found.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Allow execution as a plain script from the repository root.
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from naabcheck import checks  # noqa: E402
from naabcheck.model import REPO_ROOT, Report  # noqa: E402
from naabcheck.registry import (  # noqa: E402
    load_control_registry,
    load_source_registry,
    load_asvs_requirements,
)
from naabcheck.report import load_documents, render_report, render_summary  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    """Return the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="validate-checklists.py",
        description=(
            "Validate the structure, control identifiers, links, references and "
            "licensing metadata of the NaaB Security Checklist repository."
        ),
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="treat warnings as errors (used by CI)",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="repository root to validate (defaults to the repository containing "
        "this script)",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="print only the summary and the result",
    )
    return parser


def validate(root: Path, strict: bool = False) -> Report:
    """Run every check against ``root`` and return the populated report.

    ``strict`` is accepted for symmetry with :func:`main`: severity
    promotion (warnings failing the run) happens at rendering/exit-code
    time in ``main``, not here — this function always records warnings
    as warnings so programmatic callers see the unpromoted report.
    """
    # Fresh-run boundary: drop link-resolution caches from any previous
    # run in this process so filesystem changes are seen (A1).
    checks.clear_link_caches()
    report = Report()

    unreadable: list[str] = []
    documents = load_documents(root, unreadable)
    for entry in unreadable:
        report.error(
            "DOCUMENT-UNREADABLE",
            f"cannot read document: {entry}",
            entry.split(":", 1)[0],
        )
    report.stats["documents scanned"] = len(documents)

    # A registry that cannot be loaded is reported once, at the root
    # cause, and every check that depends on it is skipped below.
    # Substituting an empty registry instead would cascade into
    # thousands of secondary findings (every control "not registered",
    # every URL "unregistered", every mapping row "unknown standard")
    # that bury the single real problem. OSError is caught alongside
    # ValueError so a locked/unreadable file (Excel holding the CSV
    # open on Windows) reports cleanly instead of crashing.
    try:
        sources = load_source_registry(root)
    except (FileNotFoundError, ValueError, OSError) as error:
        sources = None
        report.error(
            "SOURCE-REGISTRY-UNREADABLE",
            f"cannot read the source registry: {error}",
            "references/source-registry.csv",
        )
    report.stats["sources registered"] = len(sources) if sources is not None else 0

    try:
        control_registry = load_control_registry(root)
    except (FileNotFoundError, ValueError, OSError) as error:
        control_registry = None
        report.error(
            "CONTROL-REGISTRY-UNREADABLE",
            f"cannot read the control registry: {error}",
            "references/control-registry.csv",
        )
    report.stats["controls registered"] = (
        len(control_registry) if control_registry is not None else 0
    )

    try:
        asvs_requirements = load_asvs_requirements(root)
    except (FileNotFoundError, ValueError, OSError) as error:
        asvs_requirements = None
        report.error(
            "ASVS-EXPORT-UNREADABLE",
            f"cannot read the vendored ASVS requirement list: {error}",
            "references/vendor/asvs-5.0.0-requirements.csv",
        )
    report.stats["asvs requirements vendored"] = (
        len(asvs_requirements) if asvs_requirements is not None else 0
    )

    defined_controls = sum(len(doc.controls) for doc in documents.values())
    report.stats["controls defined in documents"] = defined_controls

    checks.check_repository_structure(root, report)
    checks.check_org_consistency(root, report)
    checks.check_domain_indexes(root, documents, report)
    checks.check_checklist_structure(root, documents, report)
    checks.check_assessment_statuses(documents, report)
    if control_registry is not None:
        checks.check_control_ids(documents, control_registry, report)
        checks.check_control_references(documents, control_registry, report)
    checks.check_internal_links(root, documents, report)
    if sources is not None:
        checks.check_source_registry(documents, sources, report)
        checks.check_source_markdown_sync(root, sources, report)
    if asvs_requirements is not None:
        checks.check_asvs_citations(documents, asvs_requirements, report)
    # None means "registry failed to load and was already reported":
    # check_mappings then skips the dependent sub-checks instead of
    # cascading one root cause into a finding per mapping row.
    checks.check_mappings(
        root,
        documents,
        control_registry,
        asvs_requirements,
        report,
        sources,
    )
    checks.check_publishable_web_files(root, report)
    checks.check_markdown_hygiene(root, documents, report)
    checks.check_empty_documents(documents, report)
    checks.check_filenames(root, report)
    checks.check_orphaned_documents(root, documents, report)

    return report


def main(argv: list[str] | None = None) -> int:
    """Entry point. Returns the process exit code."""
    args = build_parser().parse_args(argv)
    root = (args.root or REPO_ROOT).resolve()

    # Windows consoles frequently default to a code page that cannot render the
    # typographic characters used in the report. Switch to UTF-8 where the
    # stream supports it, and fall back to replacing unencodable characters.
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):  # pragma: no cover - platform dependent
                pass

    report = validate(root, strict=args.strict)

    if args.quiet:
        print(render_summary(report, strict=args.strict))
    else:
        print(render_report(report, root, strict=args.strict))

    if report.errors:
        return 1
    if args.strict and report.warnings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
