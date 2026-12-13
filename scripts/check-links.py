#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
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
import http.client
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import (
    HTTPRedirectHandler,
    Request,
    build_opener,
    install_opener,
    urlopen,
)

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from naabcheck.checks import (  # noqa: E402
    _is_external,
    _rel,
    _resolve_link,
    clear_link_caches,
)
from naabcheck.model import REPO_ROOT  # noqa: E402
from naabcheck.report import load_documents  # noqa: E402

USER_AGENT = "naab-security-checklist-link-checker/0.1"

#: HTTP statuses worth retrying before a URL is declared broken. (401, 403,
#: 405, 429 and 503 are treated as "exists but refuses automated access" and
#: are not retried into a failure.)
_RETRYABLE_STATUSES = frozenset({500, 502, 504})


def _positive_int(value: str) -> int:
    """argparse type for strictly positive integers."""
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected an integer, got {value!r}")
    if number < 1:
        raise argparse.ArgumentTypeError(f"expected a positive integer, got {value!r}")
    return number


def _is_http_url(url: str) -> bool:
    """Return whether ``url`` has an http/https scheme (case-insensitive)."""
    return url.lower().startswith(("http://", "https://"))


def _is_github_url(url: str) -> bool:
    """Return whether ``url`` is an https URL on github.com (any case)."""
    try:
        parsed = urlparse(url)
    except ValueError:
        return False
    return (
        parsed.scheme.lower() == "https"
        and (parsed.hostname or "").lower() == "github.com"
    )


class _StripAuthorizationOnRedirect(HTTPRedirectHandler):
    """Never forward the ``Authorization`` header across a redirect.

    urllib's default redirect handling copies every original header
    (except ``Content-*``) onto the redirect request, so a github.com
    URL that 30x-redirects to another origin would leak the probe token
    to that origin. The token is only ever needed for the initial
    github.com request, so it is stripped on every redirect.
    """

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D102
        new_request = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new_request is not None:
            new_request.headers.pop("Authorization", None)
            new_request.unredirected_hdrs.pop("Authorization", None)
        return new_request


# Installed once so every urlopen() in this process (including retries)
# gets the stripping redirect handler.
install_opener(build_opener(_StripAuthorizationOnRedirect()))


def _external_urls(documents: dict) -> set[str]:
    """Collect every unique external HTTP(S) URL across bare, inline, and ref links."""
    urls: set[str] = set()
    for doc in documents.values():
        for url, _line in doc.bare_urls:
            if _is_http_url(url):
                urls.add(url)
        for target, _line in doc.links:
            if _is_http_url(target):
                urls.add(target)
        for _label, target in doc.reference_links.items():
            if _is_http_url(target):
                urls.add(target)
    return urls


def check_internal(root: Path, documents: dict) -> list[str]:
    """Return a list of human-readable internal link problems."""
    problems: list[str] = []
    for relative, doc in sorted(documents.items()):
        for target, line in doc.links:
            if _is_external(target):
                continue
            if not target:
                problems.append(f"{relative}:{line}: empty link destination")
                continue
            if _resolve_link(root, doc.path, target) is None:
                problems.append(f"{relative}:{line}: unresolved internal link -> {target}")
        for label, target in sorted(doc.reference_links.items()):
            if _is_external(target):
                continue
            if not target:
                problems.append(
                    f"{relative}: empty reference link destination [{label}]"
                )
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
    last_error: str | None = None

    for attempt in range(attempts):
        try:
            # A fresh Request per attempt: urlopen may mutate the object it
            # is given (redirect handling), and a reused Request can fail
            # spuriously. Construction itself can raise ValueError for a
            # malformed URL, so it stays inside the try.
            headers = {"User-Agent": USER_AGENT}
            # This repository's own github.com URLs (badges, workflow links)
            # return 404 to unauthenticated probes while the repository is
            # private. When a token is supplied (CI passes GITHUB_TOKEN),
            # authenticate github.com requests so they resolve truthfully.
            token = os.environ.get("NAAB_GITHUB_TOKEN") or os.environ.get("GITHUB_TOKEN")
            if token and _is_github_url(url):
                headers["Authorization"] = f"Bearer {token}"
            request = Request(url, method="GET", headers=headers)
            with urlopen(request, timeout=timeout) as response:  # noqa: S310
                status = getattr(response, "status", 200)
                if status is not None and int(status) >= 400:
                    if int(status) in _RETRYABLE_STATUSES and attempt + 1 < attempts:
                        last_error = f"HTTP {status}"
                        time.sleep(2 * (attempt + 1))
                        continue
                    return url, f"HTTP {status}"
                return url, None
        except HTTPError as error:
            if error.code in (401, 403, 405, 429, 503):
                # These indicate the resource exists but refuses automated access.
                return url, None
            if error.code in _RETRYABLE_STATUSES and attempt + 1 < attempts:
                last_error = f"HTTP {error.code}"
                time.sleep(2 * (attempt + 1))
                continue
            return url, f"HTTP {error.code}"
        except (URLError, TimeoutError, OSError, ValueError, http.client.HTTPException) as error:
            # ValueError covers malformed URLs (e.g. an invalid IPv6 literal)
            # that urllib raises instead of URLError; one bad URL must not
            # abort the whole pool.
            last_error = f"{type(error).__name__}: {error}"
            if attempt + 1 < attempts:
                time.sleep(2 * (attempt + 1))

    return url, last_error


def check_external(documents: dict, timeout: int, workers: int) -> list[str]:
    """Return a list of human-readable external link problems."""
    if workers < 1:
        raise ValueError(f"workers must be at least 1, got {workers}")
    if timeout < 1:
        raise ValueError(f"timeout must be at least 1 second, got {timeout}")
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
    parser.add_argument(
        "--timeout", type=_positive_int, default=15, help="per-request timeout in seconds"
    )
    parser.add_argument(
        "--workers", type=_positive_int, default=8, help="parallel probes"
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
    clear_link_caches()
    unreadable: list[str] = []
    documents = load_documents(root, unreadable)

    problems = [f"unreadable document: {entry}" for entry in unreadable]
    problems.extend(check_internal(root, documents))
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
        if not (
            os.environ.get("NAAB_GITHUB_TOKEN") or os.environ.get("GITHUB_TOKEN")
        ):
            print(
                "Note: no GitHub token supplied (NAAB_GITHUB_TOKEN/GITHUB_TOKEN); "
                "this repository's own github.com URLs will 404 while it is private."
            )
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
