# SPDX-License-Identifier: Apache-2.0
"""Shared validation library for the NaaB Security Checklist repository.

Licensed under the Apache License, Version 2.0. See ``LICENSE`` in the repository
root and ``NOTICE`` for attribution requirements.

The package is intentionally dependency-light: the Markdown parser and most
checks use only the Python standard library, while the navigation and workflow
checks additionally require PyYAML (see ``requirements-dev.txt``). The Markdown
lint gate additionally needs Node.js/npx for ``markdownlint-cli2``; see
``scripts/check-markdown.py``.
"""

from __future__ import annotations

__all__ = ["__version__"]

__version__ = "0.10.0-draft"
