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
import ipaddress
import os
import re
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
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


#: Hard caps so a typo (or a hostile invocation) cannot turn the link
#: checker into a connection flooder or hang a CI job for hours.
MAX_WORKERS = 64
MAX_TIMEOUT = 60


def _bounded_int(maximum: int):
    """Return an argparse type for integers in ``[1, maximum]``."""

    def parse(value: str) -> int:
        number = _positive_int(value)
        if number > maximum:
            raise argparse.ArgumentTypeError(
                f"expected an integer no greater than {maximum}, got {value!r}"
            )
        return number

    return parse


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


class _BlockedDestination(URLError):
    """The URL destination is not a globally routable public address."""


def _parse_numeric_part(part: str) -> int | None:
    """Parse one inet_aton-style numeric component (dec/octal/hex)."""
    if not part:
        return None
    try:
        if part.lower().startswith("0x"):
            return int(part, 16)
        if len(part) > 1 and part.startswith("0"):
            return int(part, 8)
        if part.isdigit():
            return int(part, 10)
    except ValueError:
        return None
    return None


def _parse_ip_literal(host: str):
    """Return the IP for a literal host, ``False`` for a malformed
    numeric host, or ``None`` when ``host`` is a DNS name.

    Handles the inet_aton forms browsers and resolvers accept —
    ``2130706433``, ``0x7f000001``, ``0177.0.0.1``, ``127.1`` — which
    ``ipaddress`` alone rejects and a naive checker would wave through
    as a "hostname" that then resolves to loopback.
    """
    candidate = host.strip().rstrip(".")
    if "%" in candidate:  # IPv6 zone id
        candidate = candidate.split("%", 1)[0]
    try:
        return ipaddress.ip_address(candidate)
    except ValueError:
        # Not a canonical IPv4/IPv6 literal; continue to inet_aton parsing.
        pass
    parts = candidate.split(".")
    if len(parts) > 4:
        # A trailing numeric component makes this a (malformed) IP
        # attempt in WHATWG terms, not a DNS name.
        return False if _parse_numeric_part(parts[-1]) is not None else None
    values = [_parse_numeric_part(part) for part in parts]
    if any(value is None for value in values):
        # e.g. 999.1.1.1 or 1.2.3.4.5-style overflow forms: numeric
        # looking but unparseable. Only treat as a malformed IP when
        # every component is numeric-shaped.
        if all(re.fullmatch(r"(?i)0x[0-9a-f]+|[0-9]+", part) for part in parts):
            return False
        return None
    # inet_aton: the last component fills the remaining bytes.
    limits = {1: [0xFFFFFFFF], 2: [0xFF, 0xFFFFFF], 3: [0xFF, 0xFF, 0xFFFF],
              4: [0xFF, 0xFF, 0xFF, 0xFF]}[len(values)]
    if any(value > limit for value, limit in zip(values, limits)):
        return False
    address = values[-1]
    for index, value in enumerate(values[:-1]):
        address |= value << (8 * (3 - index))
    return ipaddress.IPv4Address(address)


def _is_public_ip(ip) -> bool:
    """Return whether ``ip`` is a globally routable unicast address."""
    mapped = getattr(ip, "ipv4_mapped", None)
    if mapped is not None:
        ip = mapped
    for embedded in (
        getattr(ip, "sixtofour", None),
        getattr(ip, "teredo", None),
    ):
        if embedded is not None:
            server = embedded[0] if isinstance(embedded, tuple) else embedded
            if not _is_public_ip(server):
                return False
    return bool(
        ip.is_global
        and not ip.is_loopback
        and not ip.is_private
        and not ip.is_link_local
        and not ip.is_multicast
        and not ip.is_reserved
        and not ip.is_unspecified
    )


def _resolve_host(host: str, port: int) -> list[str]:
    """Resolve ``host`` to every A/AAAA address (stubbed in tests)."""
    infos = socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)
    return sorted({info[4][0] for info in infos})


def _validate_destination(url: str) -> None:
    """Raise :class:`_BlockedDestination` unless ``url`` is public http(s).

    Every address the host resolves to must be globally routable: a
    name returning one public and one private address is a rebinding
    attempt, not a public link. Resolution failure raises
    :class:`URLError` (a probe failure, as before).

    Note the residual TOCTOU window: the name is resolved again by
    the HTTP stack when connecting, so a TTL-0 rebinding record could
    still swap the address between check and connect. Closing that
    fully requires connecting to the validated address with SNI/Host
    pinning; the check here stops the direct and redirect cases,
    which are the ones a documentation link can actually trigger.
    """
    try:
        parsed = urlparse(url)
    except ValueError as error:
        raise _BlockedDestination(
            f"malformed URL (ValueError): {error}"
        ) from error
    if parsed.scheme.lower() not in ("http", "https"):
        raise _BlockedDestination(
            f"scheme '{parsed.scheme}' is not http/https"
        )
    host = (parsed.hostname or "").strip().rstrip(".").lower()
    if not host:
        raise _BlockedDestination("URL has no host")
    if host == "localhost" or host.endswith(".localhost"):
        raise _BlockedDestination(f"host '{host}' is loopback")
    literal = _parse_ip_literal(host)
    if literal is False:
        raise _BlockedDestination(f"host '{host}' is a malformed IP literal")
    if literal is not None:
        if not _is_public_ip(literal):
            raise _BlockedDestination(
                f"host '{host}' is not a globally routable address"
            )
        return
    try:
        port = parsed.port or (443 if parsed.scheme.lower() == "https" else 80)
    except ValueError as error:
        raise _BlockedDestination(f"malformed port: {error}") from error
    try:
        addresses = _resolve_host(host, port)
    except (socket.gaierror, UnicodeError, OSError) as error:
        raise URLError(f"DNS resolution failed for '{host}': {error}") from error
    if not addresses:
        raise URLError(f"DNS resolution returned no addresses for '{host}'")
    for address in addresses:
        try:
            ip = ipaddress.ip_address(address.split("%", 1)[0])
        except ValueError:
            raise _BlockedDestination(
                f"host '{host}' resolved to an unparseable address"
            ) from None
        if not _is_public_ip(ip):
            raise _BlockedDestination(
                f"host '{host}' resolves to a non-global address"
            )


_SENSITIVE_QUERY_KEYS = (
    "token", "secret", "password", "passwd", "api_key", "apikey",
    "auth", "signature", "session", "cookie", "credential", "private",
    "access_key", "key",
)


def _redact_url(url: str) -> str:
    """Return ``url`` with userinfo and sensitive query values hidden.

    Failure output ends up in CI logs; a cited URL carrying embedded
    credentials or a signed query string must not be republished
    there verbatim.
    """
    try:
        parsed = urlparse(url)
    except ValueError:
        return "<malformed URL>"
    netloc = parsed.netloc
    if "@" in netloc:
        netloc = "***@" + netloc.rsplit("@", 1)[1]

    def redact_pairs(text: str) -> str:
        pairs = parse_qsl(text, keep_blank_values=True)
        if not pairs:
            return text
        return urlencode(
            [
                (
                    key,
                    "REDACTED"
                    if any(marker in key.lower() for marker in _SENSITIVE_QUERY_KEYS)
                    else value,
                )
                for key, value in pairs
            ]
        )

    return urlunparse(
        parsed._replace(
            netloc=netloc,
            query=redact_pairs(parsed.query),
            fragment=redact_pairs(parsed.fragment)
            if "=" in parsed.fragment
            else parsed.fragment,
        )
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
        # Every redirect target is re-validated against the same
        # destination policy as the initial URL (http/https only,
        # globally routable host): a public URL that 30x-redirects to
        # 169.254.169.254 or file:/// is the standard SSRF laundering
        # path and must not be followed.
        _validate_destination(newurl)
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
        # Destination policy first, before any request (and before
        # the GitHub token is even considered), re-validated on every
        # attempt: non-http(s) schemes and non-global hosts are never
        # probed, and a name that first fails to resolve must not be
        # connected to unchecked if it resolves privately on retry.
        # A blocked destination is not retried — it will not become
        # public by asking again. A DNS failure is a probe failure
        # and follows the normal retry path.
        try:
            _validate_destination(url)
        except _BlockedDestination as error:
            return url, f"blocked destination: {error.reason}"
        except URLError as error:
            last_error = f"URLError: {error.reason}"
            if attempt + 1 < attempts:
                time.sleep(2 * (attempt + 1))
                continue
            return url, last_error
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
        except _BlockedDestination as error:
            # A redirect tried to leave the public internet; not retried.
            return url, f"blocked destination: {error.reason}"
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
    if not 1 <= workers <= MAX_WORKERS:
        raise ValueError(
            f"workers must be between 1 and {MAX_WORKERS}, got {workers}"
        )
    if not 1 <= timeout <= MAX_TIMEOUT:
        raise ValueError(
            f"timeout must be between 1 and {MAX_TIMEOUT} seconds, got {timeout}"
        )
    urls = _external_urls(documents)

    problems: list[str] = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for url, error in pool.map(lambda item: _probe(item, timeout), sorted(urls)):
            if error:
                # Redacted: userinfo/signed-query credentials in a
                # cited URL must not be republished into CI logs,
                # including when an error message echoes the URL.
                safe_error = error.replace(url, _redact_url(url))
                problems.append(
                    f"external link failed: {_redact_url(url)} ({safe_error})"
                )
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
        "--timeout",
        type=_bounded_int(MAX_TIMEOUT),
        default=15,
        help=f"per-request timeout in seconds (max {MAX_TIMEOUT})",
    )
    parser.add_argument(
        "--workers",
        type=_bounded_int(MAX_WORKERS),
        default=8,
        help=f"parallel probes (max {MAX_WORKERS})",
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
