"""Shared validation library for the NaaB Security Checklist repository.

Licensed under the Apache License, Version 2.0. See ``LICENSE`` in the repository
root and ``NOTICE`` for attribution requirements.

The package is intentionally dependency-light. It uses only the Python standard
library so that it runs on a clean checkout; ``markdown-it-py`` and ``PyYAML``
are used opportunistically when installed, but are never required.
"""

from __future__ import annotations

__all__ = ["__version__"]

__version__ = "0.1.0"
