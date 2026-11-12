"""Repository scanning and report rendering for the NaaB validator.

Licensed under the Apache License, Version 2.0.
"""

from __future__ import annotations

from pathlib import Path

from .model import (
    DOC_ROOTS,
    EXCLUDED_DIR_NAMES,
    EXCLUDED_PATH_PREFIXES,
    ROOT_DIRECTORIES,
    ROOT_DOCUMENTS,
    Document,
    Report,
)
from .parser import parse_document

#: File extensions treated as documents.
DOCUMENT_SUFFIXES = (".md", ".csv", ".yaml", ".yml")


def iter_document_paths(root: Path) -> list[Path]:
    """Return every document path in the repository, excluding vendored and test data."""
    paths: list[Path] = []

    for directory in DOC_ROOTS + ROOT_DIRECTORIES:
        base = root / directory
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix.lower() not in DOCUMENT_SUFFIXES:
                continue
            relative = path.relative_to(root)
            if relative.parts[0] in EXCLUDED_PATH_PREFIXES:
                continue
            if any(part in EXCLUDED_DIR_NAMES for part in relative.parts):
                continue
            paths.append(path)

    for name in ROOT_DOCUMENTS:
        path = root / name
        if path.is_file():
            paths.append(path)

    return sorted(paths)


def load_documents(root: Path) -> dict[str, Document]:
    """Parse every document in the repository."""
    documents: dict[str, Document] = {}
    for path in iter_document_paths(root):
        relative = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = path.read_text(encoding="utf-8", errors="replace")
        documents[relative] = parse_document(path, relative, text)
    return documents


def render_report(report: Report, root: Path, strict: bool = False) -> str:
    """Render the findings as a human-readable report."""
    lines: list[str] = []
    lines.append("=" * 72)
    lines.append("NaaB Security Checklist — repository validation")
    lines.append("=" * 72)
    lines.append(f"Repository root: {root}")
    lines.append(f"Mode: {'strict (warnings are errors)' if strict else 'standard'}")
    lines.append("")

    for label, findings in (
        ("ERRORS", report.errors),
        ("WARNINGS", report.warnings),
    ):
        if not findings:
            continue
        lines.append(f"{label} ({len(findings)})")
        lines.append("-" * 72)
        for finding in findings:
            lines.append(finding.format())
        lines.append("")

    lines.append("-" * 72)
    lines.append("Summary")
    lines.append("-" * 72)
    for key in sorted(report.stats):
        lines.append(f"  {key:<44} {report.stats[key]:>6}")
    lines.append(f"  {'errors':<44} {len(report.errors):>6}")
    lines.append(f"  {'warnings':<44} {len(report.warnings):>6}")
    lines.append("")

    if report.errors:
        lines.append("RESULT: FAILED — one or more errors must be fixed.")
    elif strict and report.warnings:
        lines.append("RESULT: FAILED — strict mode promotes warnings to errors.")
    else:
        lines.append("RESULT: PASSED")
    lines.append("")

    return "\n".join(lines)
