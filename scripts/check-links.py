#!/usr/bin/env python3
"""Standalone internal and external link checker.

Licensed under the Apache License, Version 2.0.

Usage
-----
    py -3 scripts/check-links.py                  # internal links only
    py -3 scripts/check-links.py --external       # also test external URLs
    py -3 scripts/check-links.py --external --timeout 15

Exit status is ``0`` when every link resolves and ``1`` otherwise.
"""

from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from naabcheck.checks import _is_external, _rel, _resolve_link  # noqa: E402
from naabcheck.model import REPO_ROOT  # noqa: E402
from naabcheck.report import load_documents  # noqa: E402

USER_AGENT = "naab-security-checklist-link-checker/0.1 (+https://example.invalid)"


def _external_urls(documents: dict) -> set[str]:
    """Collect every unique external HTTP(S) URL across bare, inline, and ref links."""
    urls: set[str] = set()
    for doc in documents.values():
        for url, _line in doc.bare_urls:
            if url.startswith(("http://", "https://")):
                urls.add(url)
        for target, _line in doc.links:
            if target.startswith(("http://", "https://")):
                urls.add(target)
        for _label, target in doc.reference_links.items():
            if target.startswith(("http://", "https://")):
                urls.add(target)
    return urls


def check_internal(root: Path, documents: dict) -> list[str]:
    """Return a list of human-readable internal link problems."""
    problems: list[str] = []
    for relative, doc in sorted(documents.items()):
        for target, line in doc.links:
            if _is_external(target):
                continue
            if _resolve_link(root, doc.path, target) is None:
                problems.append(f"{relative}:{line}: unresolved internal link -> {target}")
        for label, target in sorted(doc.reference_links.items()):
            if _is_external(target):
                continue
            if _resolve_link(root, doc.path, target) is None:
                problems.append(
                    f"{relative}: unresolved internal reference link [{label}] -> {target}"
                )
    return problems


def _probe(url: str, timeout: int, attempts: int = 3) -> tuple[str, str | None]:
    """Return ``(url, error_or_none)`` after probing an external URL.

    A transient timeout is retried before the URL is reported as broken:
    several standards publishers rate-limit automated requests, and a single
    slow response is not evidence that a link is dead.
    """
    request = Request(url, method="GET", headers={"User-Agent": USER_AGENT})
    last_error: str | None = None

    for attempt in range(attempts):
        try:
            with urlopen(request, timeout=timeout) as response:  # noqa: S310
                status = getattr(response, "status", 200)
                if status is not None and int(status) >= 400:
                    return url, f"HTTP {status}"
                return url, None
        except HTTPError as error:
            if error.code in (401, 403, 405, 429, 503):
                # These indicate the resource exists but refuses automated access.
                return url, None
            return url, f"HTTP {error.code}"
        except (URLError, TimeoutError, OSError) as error:
            last_error = f"{type(error).__name__}: {error}"
            if attempt + 1 < attempts:
                time.sleep(2 * (attempt + 1))

    return url, last_error


def check_external(documents: dict, timeout: int, workers: int) -> list[str]:
    """Return a list of human-readable external link problems."""
    urls = _external_urls(documents)

    problems: list[str] = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for url, error in pool.map(lambda item: _probe(item, timeout), sorted(urls)):
            if error:
                problems.append(f"external link failed: {url} ({error})")
    return problems


def main(argv: list[str] | None = None) -> int:
    """Entry point. Returns the process exit code."""
    parser = argparse.ArgumentParser(
        prog="check-links.py",
        description="Check internal and optional external documentation links.",
    )
    parser.add_argument(
        "--external",
        action="store_true",
        help="also probe external URLs over the network",
    )
    parser.add_argument("--timeout", type=int, default=15, help="per-request timeout")
    parser.add_argument("--workers", type=int, default=8, help="parallel probes")
    parser.add_argument("--root", type=Path, default=None, help="repository root")
    args = parser.parse_args(argv)

    root = (args.root or REPO_ROOT).resolve()
    documents = load_documents(root)

    problems = check_internal(root, documents)
    internal_count = sum(
        1
        for doc in documents.values()
        for target, _ in doc.links
        if not _is_external(target)
    ) + sum(
        1
        for doc in documents.values()
        for target in doc.reference_links.values()
        if not _is_external(target)
    )

    print(f"Internal links checked: {internal_count}")
    if args.external:
        external_count = len(_external_urls(documents))
        print(f"External URLs probed:    {external_count}")
        problems.extend(check_external(documents, args.timeout, args.workers))

    if problems:
        print()
        for problem in problems:
            print(f"  {problem}")
        print(f"\n{len(problems)} link problem(s) found.", file=sys.stderr)
        return 1

    print("All links resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
